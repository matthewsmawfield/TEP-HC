#!/usr/bin/env python3
"""
Step 00b: Install Dependencies and Data (ULTRA-ROBUST)
========================================================
Automatically installs Cobaya, Planck likelihoods, and downloads required data.
With RETRY logic, INTEGRITY checks, and PARALLEL downloads.

Outputs:
    - logs/step_00b_install.log
    - data/cobaya/*.yaml (configuration files)
    - ~/.cobaya/ (Planck likelihoods cached here)
"""

import sys
import os
import subprocess
import threading
import time
import shutil
import urllib.request
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from scripts.utils.logger import TEPLogger, set_step_logger, print_status

# Set packages path - use existing if available, otherwise local
# Check for external packages path from environment variable or default location
EXTERNAL_PACKAGES = os.environ.get("COBAYA_EXTERNAL_PACKAGES", "")
EXISTING_PACKAGES_PATH = Path(EXTERNAL_PACKAGES) if EXTERNAL_PACKAGES else PROJECT_ROOT.parent.parent / "TVP" / "TVP" / "data" / "external" / "cosmology_likelihoods"
LOCAL_PACKAGES_PATH = PROJECT_ROOT / "data" / "external" / "cobaya_packages"

# Use existing path if it has data, otherwise use local
if EXISTING_PACKAGES_PATH.exists() and (EXISTING_PACKAGES_PATH / "data" / "planck_2018").exists():
    PACKAGES_PATH = EXISTING_PACKAGES_PATH
else:
    PACKAGES_PATH = LOCAL_PACKAGES_PATH
    PACKAGES_PATH.mkdir(parents=True, exist_ok=True)

os.environ["COBAYA_PACKAGES_PATH"] = str(PACKAGES_PATH)

# Detect MPI availability - only disable if mpirun not available
_MPI_AVAILABLE = subprocess.run(["which", "mpirun"], capture_output=True).returncode == 0
if not _MPI_AVAILABLE:
    os.environ["COBAYA_NOMPI"] = "1"


def format_bytes(size_bytes) -> str:
    """Convert bytes to human readable format."""
    try:
        size_bytes = float(size_bytes)
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if abs(size_bytes) < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} PB"
    except (TypeError, ValueError):
        return str(size_bytes)


def format_time(seconds: float) -> str:
    """Format seconds as MM:SS or HH:MM:SS."""
    hours = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


class RobustDownloader:
    """Ultra-robust downloader with retry, integrity checks, and parallel support."""
    
    def __init__(self, max_retries: int = 3, timeout: int = 1800):
        self.max_retries = max_retries
        self.timeout = timeout
        self.results: Dict[str, Dict] = {}
        self._lock = threading.Lock()
    
    def check_network(self) -> bool:
        """Check if we have internet connectivity."""
        try:
            urllib.request.urlopen('https://pypi.org', timeout=5)
            return True
        except Exception:
            return False
    
    def check_disk_space(self, path: Path, required_gb: float = 15.0) -> bool:
        """Check if sufficient disk space is available."""
        try:
            stat = shutil.disk_usage(path)
            free_gb = stat.free / (1024**3)
            if free_gb < required_gb:
                print_status(f"  ✗ Insufficient disk space: {free_gb:.1f}GB free, {required_gb}GB required", "ERROR")
                return False
            print_status(f"  ✓ Disk space OK: {free_gb:.1f}GB free")
            return True
        except Exception as e:
            print_status(f"  ⚠ Could not check disk space: {e}", "WARNING")
            return True  # Assume OK if we can't check
    
    def check_cobaya_install(self, likelihood: str, packages_path: Path) -> Tuple[bool, str]:
        """Check if a likelihood is properly installed with real data."""
        # Ask the installed Cobaya component about its own data/version layout.
        # Likelihood code ships with Cobaya; BAO and SN observations do not.
        try:
            from cobaya.component import get_component_class
            component = get_component_class(likelihood, kind="likelihood")
            if not component.is_installed(path=str(packages_path)):
                return False, "Cobaya reports missing or incomplete installation"
            if likelihood.startswith("bao."):
                defaults = component.get_defaults()
                for key in ("measurements_file", "cov_file", "invcov_file"):
                    filename = defaults.get(key)
                    if filename:
                        target = packages_path / "data" / filename
                        if not target.is_file() or target.stat().st_size == 0:
                            return False, f"Missing BAO input: {target}"
            elif likelihood.startswith("sn."):
                # This loads the dataset and referenced observations/covariance,
                # rather than treating the containing directory as sufficient.
                instance = component(packages_path=str(packages_path))
                instance.close()
            return True, "Cobaya installation and required BAO/SN inputs checked"
        except Exception as exc:
            return False, f"{type(exc).__name__}: {exc}"

    def download_with_retry(self, likelihood: str, packages_path: Path, force: bool = False) -> Dict:
        """Download a likelihood with retry logic and integrity verification."""
        result = {
            "likelihood": likelihood,
            "success": False,
            "attempts": 0,
            "error": None,
            "verification": None
        }
        
        # Skip if already installed and not forcing
        if not force:
            ok, msg = self.check_cobaya_install(likelihood, packages_path)
            if ok:
                result["success"] = True
                result["verification"] = f"Already installed: {msg}"
                return result
        
        # Try download with exponential backoff
        for attempt in range(1, self.max_retries + 1):
            result["attempts"] = attempt
            print_status(f"      Attempt {attempt}/{self.max_retries}: cobaya-install {likelihood}")
            
            try:
                cmd = [sys.executable, "-m", "cobaya.install", likelihood, "--force", "-p", str(packages_path)]
                
                # subprocess.run enforces the deadline even when the installer
                # produces no newline/output; blocking readline cannot do that.
                process = subprocess.run(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, timeout=self.timeout,
                )
                output_lines = process.stdout.splitlines(keepends=True)

                if process.returncode == 0:
                    # Verify installation
                    ok, msg = self.check_cobaya_install(likelihood, packages_path)
                    if ok:
                        result["success"] = True
                        result["verification"] = msg
                        return result
                    else:
                        result["error"] = f"Download OK but verification failed: {msg}"
                else:
                    stderr = ''.join(output_lines[-10:]) if output_lines else "Unknown error"
                    result["error"] = f"cobaya-install failed: {stderr[:200]}"
                
            except (TimeoutError, subprocess.TimeoutExpired) as e:
                result["error"] = str(e)
            except Exception as e:
                result["error"] = f"Exception: {e}"
            
            # Retry with backoff
            if attempt < self.max_retries:
                wait_time = 2 ** attempt  # Exponential backoff: 2, 4, 8 seconds
                print_status(f"      Retrying in {wait_time}s...")
                time.sleep(wait_time)
        
        return result
    
    def download_parallel(self, likelihoods: List[Tuple[str, dict]], packages_path: Path, 
                          force: bool = False, max_workers: int = 2) -> Dict[str, Dict]:
        """Download multiple likelihoods in parallel with thread pool."""
        results = {}
        
        # Every requested likelihood is checked/installed, including BAO and SN.
        to_download = likelihoods

        if not to_download:
            return results
        
        print_status(f"      Downloading {len(to_download)} likelihood(s) in parallel (max {max_workers} at a time)")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all download tasks
            future_to_like = {
                executor.submit(self.download_with_retry, l, packages_path, force): (l, i)
                for l, i in to_download
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_like):
                likelihood, info = future_to_like[future]
                try:
                    result = future.result()
                    results[likelihood] = result
                    
                    if result["success"]:
                        print_status(f"  ✓ {info['name']}: {result['verification']}")
                    else:
                        print_status(f"  ✗ {info['name']}: {result['error']}", "ERROR")
                        
                except Exception as e:
                    results[likelihood] = {
                        "likelihood": likelihood,
                        "success": False,
                        "error": str(e)
                    }
                    print_status(f"  ✗ {info['name']}: {e}", "ERROR")
        
        return results


class Step00bInstall:
    """Step 00b: Install dependencies and download data."""
    
    STEP_NAME = "00b_install"
    STEP_DESCRIPTION = "Install Dependencies and Download Data"
    
    def __init__(self):
        self.root_dir = PROJECT_ROOT
        self.log_dir = self.root_dir / "logs"
        self.log_dir.mkdir(exist_ok=True)
        self.data_dir = self.root_dir / "data"
        
        log_file = self.log_dir / f"step_{self.STEP_NAME}.log"
        self.logger = TEPLogger(f"step_{self.STEP_NAME}", log_file)
        set_step_logger(self.logger)
    
    def run(self, force_install: bool = False, skip_planck: bool = False) -> dict:
        """Execute installation step."""
        print_status(f"STEP {self.STEP_NAME}: {self.STEP_DESCRIPTION}", "TITLE")
        print_status(f"Started at: {datetime.now().isoformat()}", "INFO")
        
        results = {
            "step": self.STEP_NAME,
            "timestamp": datetime.now().isoformat(),
            "packages_installed": [],
            "cobaya_available": False,
            "planck_likelihoods": {},
            "status": "RUNNING"
        }
        
        try:
            # Check current environment
            print_status("Checking Python environment...", "PROCESS")
            results["python_executable"] = str(sys.executable)
            results["python_version"] = sys.version.split()[0]
            print_status(f"  Python: {results['python_version']}")
            
            # Install base packages if needed
            if not self._check_base_packages() or force_install:
                print_status("Installing base packages...", "PROCESS")
                self._install_base_packages()
            else:
                print_status("  ✓ Base packages already available")
            
            # Check/install Cobaya
            results["cobaya_available"] = self._check_cobaya()
            if not results["cobaya_available"] or force_install:
                print_status("Installing Cobaya...", "PROCESS")
                if self._install_cobaya():
                    results["cobaya_available"] = True
            else:
                print_status("  ✓ Cobaya already available")
            
            # Download Planck likelihoods if Cobaya available
            if skip_planck:
                print_status("⚠ Skipping Planck download (--skip-planck specified)", "WARNING")
                print_status("  MCMC still requires installed real likelihood data; no dry-run fallback exists.")
            elif results["cobaya_available"]:
                results["planck_likelihoods"] = self._install_planck_likelihoods(force=force_install)
            else:
                raise RuntimeError("Cobaya installation failed; cannot acquire required likelihoods")
            if not results["cobaya_available"]:
                raise RuntimeError("Cobaya installation failed")
            if not skip_planck:
                missing = [name for name, ok in results["planck_likelihoods"].items() if not ok]
                if missing:
                    raise RuntimeError("Required likelihood installation failed: " + ", ".join(missing))
            
            # Install mpi4py for M4 Pro parallel support
            print_status("\n🔄 Checking MPI support for M4 Pro...", "PROCESS")
            results["mpi4py_installed"] = self._install_mpi4py()
            
            # Install hi_class for TEP-modified gravity calculations
            print_status("\n🔭 Checking hi_class (modified gravity Boltzmann solver)...", "PROCESS")
            results["hi_class_installed"] = self._install_hi_class(force=force_install)
            if not results["hi_class_installed"]:
                raise RuntimeError("Required patched hi_class installation failed")
            
            # Create test configuration
            self._create_test_config()
            
            results["status"] = "SUCCESS"
            print_status(f"\nSTEP {self.STEP_NAME} COMPLETED", "SUCCESS")
            
        except Exception as e:
            results["status"] = "ERROR"
            results["error"] = str(e)
            print_status(f"Step failed: {e}", "ERROR")
            raise
        
        return results
    
    def _check_base_packages(self) -> bool:
        """Check if base packages from requirements.txt are installed."""
        requirements_file = PROJECT_ROOT / "requirements.txt"
        
        # Check core packages first
        core_packages = ["numpy", "scipy", "pandas", "matplotlib", "yaml"]
        for pkg in core_packages:
            try:
                __import__(pkg.replace("yaml", "pyyaml").replace("pyyaml", "yaml"))
            except ImportError:
                return False
        
        # Check if requirements.txt exists and has additional packages
        if requirements_file.exists():
            with open(requirements_file) as f:
                for line in f:
                    line = line.strip()
                    # Skip comments and empty lines
                    if not line or line.startswith('#') or line.startswith('('):
                        continue
                    # Parse package name (before >=, ==, etc.)
                    pkg = line.split('>=')[0].split('==')[0].split('<')[0].strip()
                    if pkg and not pkg.startswith('#'):
                        try:
                            __import__(pkg.replace('-', '_'))
                        except ImportError:
                            return False
        return True
    
    def _install_base_packages(self):
        """Install required Python packages from requirements.txt."""
        requirements_file = PROJECT_ROOT / "requirements.txt"
        
        if requirements_file.exists():
            print_status(f"Installing packages from requirements.txt...")
            cmd = [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            success = result.returncode == 0
        else:
            # Fallback to core packages
            packages = [
                "numpy>=1.20", "scipy>=1.7", "pandas>=1.3",
                "matplotlib>=3.4", "pyyaml>=5.4", "requests>=2.25"
            ]
            print_status(f"Installing {len(packages)} base packages...")
            cmd = [sys.executable, "-m", "pip", "install", "--progress-bar", "on"] + packages
            result = subprocess.run(cmd, capture_output=True, text=True)
            success = result.returncode == 0
        
        if success:
            print_status("  ✓ Base packages installed successfully")
        else:
            raise RuntimeError("Base package installation failed: " + result.stderr[-1000:])
    
    def _install_openmpi(self) -> bool:
        """Install OpenMPI system package (macOS only)."""
        print_status("Checking OpenMPI availability...")
        
        # Check if mpirun already exists
        result = subprocess.run(["which", "mpirun"], capture_output=True)
        if result.returncode == 0:
            print_status("  ✓ OpenMPI already installed")
            return True
        
        # Only auto-install on macOS with Homebrew
        if sys.platform == "darwin":
            # Check if Homebrew is available
            brew_check = subprocess.run(["which", "brew"], capture_output=True)
            if brew_check.returncode != 0:
                print_status("  ⚠ Homebrew not found. Cannot auto-install OpenMPI.", "WARNING")
                print_status("     Install manually: brew install openmpi", "INFO")
                return False
            
            print_status("  Installing OpenMPI via Homebrew (this may take 2-3 minutes)...")
            try:
                result = subprocess.run(
                    ["brew", "install", "openmpi"],
                    capture_output=True,
                    text=True,
                    timeout=300
                )
                if result.returncode == 0:
                    print_status("  ✓ OpenMPI installed successfully")
                    return True
                else:
                    print_status(f"  ⚠ OpenMPI installation failed: {result.stderr[:100]}", "WARNING")
                    return False
            except subprocess.TimeoutExpired:
                print_status("  ⚠ OpenMPI installation timed out", "WARNING")
                return False
            except Exception as e:
                print_status(f"  ⚠ OpenMPI installation error: {e}", "WARNING")
                return False
        else:
            # Linux - suggest apt/yum
            print_status("  ⚠ OpenMPI not found. On Linux, install with:", "WARNING")
            print_status("     sudo apt-get install openmpi-bin libopenmpi-dev", "INFO")
            return False
    
    def _install_mpi4py(self) -> bool:
        """Install mpi4py for M4 Pro parallel MCMC support."""
        print_status("Checking MPI support for M4 Pro...")
        
        # First ensure OpenMPI is installed
        openmpi_installed = self._install_openmpi()
        
        try:
            import mpi4py
            print_status("  ✓ mpi4py already installed")
            if openmpi_installed:
                print_status("  ✓ MPI parallel mode available (10x speedup!)", "SUCCESS")
            return True
        except ImportError:
            print_status("  Installing mpi4py for parallel MCMC chains...")
            
            cmd = [sys.executable, "-m", "pip", "install", "mpi4py>=3.1.0"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            success = result.returncode == 0
            
            if success:
                print_status("  ✓ mpi4py installed successfully")
                if openmpi_installed:
                    print_status("  ✓ MPI parallel mode now available!", "SUCCESS")
                return True
            else:
                print_status("  ⚠ mpi4py installation failed (optional for parallel MCMC)", "WARNING")
                return False
    
    def _check_cobaya(self) -> bool:
        """Check if Cobaya is installed."""
        try:
            import cobaya
            return True
        except ImportError:
            return False
    
    def _install_cobaya(self) -> bool:
        """Install Cobaya with verbose progress."""
        print_status("Installing Cobaya MCMC sampler...")
        print_status("  This includes: cobaya, getdist, and dependencies")
        print_status("  Estimated time: 2-3 minutes")
        
        cmd = [sys.executable, "-m", "pip", "install", "--progress-bar", "on", "cobaya[getdist]"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        success = result.returncode == 0
        
        if success:
            print_status("  ✓ Cobaya installed successfully")
            return True
        else:
            print_status("  ✗ Cobaya installation failed", "ERROR")
            return False
    
    def _get_directory_size(self, path: Path) -> int:
        """Get total size of directory in bytes."""
        total = 0
        try:
            for item in path.rglob('*'):
                if item.is_file():
                    total += item.stat().st_size
        except Exception:
            pass
        return total
    
    def _check_likelihood_installed(self, likelihood_name: str) -> bool:
        """Check if a likelihood is properly installed with actual data."""
        ok, _ = RobustDownloader().check_cobaya_install(likelihood_name, PACKAGES_PATH)
        return ok

    def _install_planck_likelihoods(self, force: bool = False) -> dict:
        """Download Planck 2018 + BAO + SN likelihoods using Cobaya with intelligent skip logic."""
        likelihoods = {
            # Planck 2018 (CMB) - requires external data download
            "planck_2018_highl_plik.TTTEEE": {"name": "Planck 2018 High-L TTTEEE", "size": "~6 GB", "done": False, "installed": False, "required": True},
            "planck_2018_lowl.TT": {"name": "Planck 2018 Low-L TT", "size": "~50 MB", "done": False, "installed": False, "required": True},
            "planck_2018_lowl.EE": {"name": "Planck 2018 Low-L EE", "size": "~50 MB", "done": False, "installed": False, "required": True},
            "planck_2018_lensing.native": {"name": "Planck 2018 Lensing", "size": "~3 GB", "done": False, "installed": False, "required": True},
            # BAO likelihood code is bundled; observational data must be installed
            "bao.sdss_dr12_consensus_final": {"name": "BAO SDSS DR12 Consensus", "size": "external data", "done": False, "installed": False, "required": True},
            # Supernova observations and covariance must be installed
            "sn.pantheonplus": {"name": "SN Pantheon+", "size": "external data", "done": False, "installed": False, "required": True},
        }
        
        if not self._check_cobaya():
            print_status("⚠ Cannot install Planck likelihoods (Cobaya not available)", "WARNING")
            return {k: v["done"] for k, v in likelihoods.items()}
        
        # Check which likelihoods are already installed
        print_status("Checking existing installations...")
        already_installed = []
        need_download = []
        
        for likelihood, info in likelihoods.items():
            if not force and self._check_likelihood_installed(likelihood):
                info["installed"] = True
                info["done"] = True
                already_installed.append(info['name'])
            else:
                need_download.append((likelihood, info))
        
        if already_installed:
            print_status(f"  ✓ Found {len(already_installed)} already installed:")
            for name in already_installed:
                print_status(f"    • {name}")
        
        if not need_download:
            print_status("")
            print_status("=" * 60)
            print_status("ALL PLANCK LIKELIHOODS ALREADY INSTALLED")
            print_status("=" * 60)
            print_status("Use --force-install to re-download if needed")
            print_status("=" * 60)
            return {k: v["done"] for k, v in likelihoods.items()}
        
        print_status(f"  → {len(need_download)} likelihood(s) need installation")
        print_status("")
        
        # Estimate large Planck downloads; BAO/SN archives are smaller.
        size_map = {
            'highl': 6.0, 'lensing': 3.0, 'lowl': 0.05
        }
        total_size = 0
        for k, info in need_download:
            for key, size in size_map.items():
                if key in k.lower():
                    total_size += size
                    break
        
        print_status("=" * 60)
        print_status("PLANCK 2018 LIKELIHOOD INSTALLATION (ULTRA-ROBUST)")
        print_status("=" * 60)
        print_status(f"To download: {len(need_download)} likelihood(s)")
        print_status(f"Total download size: ~{total_size:.1f} GB")
        print_status(f"Max parallel downloads: 2 (to avoid overwhelming server)")
        print_status(f"Max retries per package: 3")
        print_status(f"Estimated time: 15-25 minutes")
        print_status("=" * 60)
        print_status("")
        
        # Pre-flight checks
        print_status("🔍 Pre-flight checks...")
        # Use determined packages path
        packages_path = PACKAGES_PATH
        packages_path.mkdir(parents=True, exist_ok=True)
        
        downloader = RobustDownloader(max_retries=3, timeout=1800)
        
        # Check network
        if not downloader.check_network():
            print_status("  ✗ No internet connectivity detected!", "ERROR")
            return {k: False for k in likelihoods.keys()}
        print_status("  ✓ Network connectivity OK")
        
        # Check disk space
        if not downloader.check_disk_space(packages_path, required_gb=15.0):
            return {k: False for k in likelihoods.keys()}
        
        print_status("")
        
        # Perform parallel downloads with retry
        start_time = time.time()
        results = downloader.download_parallel(need_download, packages_path, force=force, max_workers=2)
        
        # Update info with results
        completed = len(already_installed)
        for likelihood, result in results.items():
            likelihoods[likelihood]["done"] = result["success"]
            if result["success"]:
                completed += 1
        
        total_elapsed = time.time() - start_time
        
        # Post-installation verification
        print_status("\n🔍 Verifying installations...")
        verified = 0
        for likelihood, info in list(need_download):
            if info["done"]:
                if self._check_likelihood_installed(likelihood):
                    print_status(f"  ✓ {info['name']}: Verified installed")
                    verified += 1
                else:
                    print_status(f"  ✗ {info['name']}: Installation incomplete", "ERROR")
                    info["done"] = False
        
        print_status("")
        print_status("=" * 60)
        print_status(f"INSTALLATION SUMMARY ({format_time(total_elapsed)} total)")
        print_status("=" * 60)
        
        # Group by category
        categories = {
            "Planck 2018 (CMB)": [k for k in likelihoods.keys() if 'planck' in k],
            "BAO Data": [k for k in likelihoods.keys() if 'bao' in k],
            "Supernova Data": [k for k in likelihoods.keys() if 'sn.' in k],
        }
        
        for cat_name, cat_likes in categories.items():
            cat_present = [k for k in cat_likes if likelihoods[k]["done"] or likelihoods[k].get("installed")]
            cat_total = len(cat_likes)
            print_status(f"\n{cat_name}: {len(cat_present)}/{cat_total}")
            for k in cat_likes:
                info = likelihoods[k]
                if info.get("installed"):
                    status = "✓ (already present)"
                elif info["done"]:
                    status = "✓ (just installed)"
                elif info.get("required"):
                    status = "✗ REQUIRED - FAILED"
                else:
                    status = "✗ (failed)"
                print_status(f"  {info['name']}: {status}")
        
        total = len(likelihoods)
        success_rate = sum([1 for v in likelihoods.values() if v["done"]]) / total * 100
        print_status(f"\n  Complete: {success_rate:.0f}% ({completed}/{total})")
        
        # Check if all required are installed
        required_missing = [v['name'] for k, v in likelihoods.items() if v.get('required') and not (v['done'] or v.get('installed'))]
        if required_missing:
            print_status(f"\n⚠ REQUIRED LIKELIHOODS MISSING:", "ERROR")
            for name in required_missing:
                print_status(f"  • {name}", "ERROR")
            print_status("\nStep 06 (MCMC) will FAIL without these likelihoods.", "ERROR")
            print_status("Re-run with --force-install to retry.", "WARNING")
        else:
            print_status(f"\n✓ ALL REQUIRED LIKELIHOODS INSTALLED - Step 06 can proceed", "SUCCESS")
        
        print_status("=" * 60)
        
        return {k: v["done"] for k, v in likelihoods.items()}
    
    class _ProgressCapture:
        """Capture and display progress from Cobaya install."""
        def __init__(self, stdout, name):
            self.stdout = stdout
            self.name = name
            self.last_line = ""
            
        def write(self, text):
            text = str(text)
            # Filter and show relevant progress lines
            if any(keyword in text.lower() for keyword in 
                   ['downloading', 'extracting', 'installing', 'progress', 
                    'unpacking', 'completed', 'mb/s', 'kb/s', '%']):
                line = text.strip()
                if line and line != self.last_line:
                    print(f"\r        → {line[:60]}{'...' if len(line) > 60 else ''}", end='', flush=True)
                    self.last_line = line
            self.stdout.write(text)
            
        def flush(self):
            self.stdout.flush()
    
    def _create_test_config(self):
        """Create a minimal test configuration."""
        config_dir = self.data_dir / "cobaya"
        config_dir.mkdir(parents=True, exist_ok=True)
        
        # Minimal config already created in step_05
        print_status("  ✓ Test configurations ready")
    
    def _verify_patched_hi_class(self) -> bool:
        """Verify the pinned patched hi_class build exists and supports tep_mode.

        The production cobaya yamls pin `path: external/hi_class/hi_class`, so
        what matters is that *that* build exists and carries the TEP patches —
        not merely that some `classy` module is importable in the ambient
        environment (a vanilla PyPI/classy CLASS build would otherwise trick
        the installer into skipping the patched build entirely).
        """
        import glob as _glob
        hi_root = self.root_dir / "external" / "hi_class" / "hi_class"
        build_libs = sorted(_glob.glob(str(hi_root / "build" / "lib.*")))
        if not build_libs:
            return False
        probe = (
            "import sys;"
            f"sys.path.insert(0, {build_libs[-1]!r});"
            "from classy import Class;"
            "c=Class();"
            "c.set({'output':'tCl','tep_mode':'yes','epsilon_T':0.006,'z_T':5.0,'n_T':2.0,"
            "'H0':67.4,'omega_b':0.02237,'omega_cdm':0.12,'A_s':2.1e-9,'n_s':0.965,'tau_reio':0.054});"
            "c.compute()"
        )
        try:
            result = subprocess.run(
                [sys.executable, "-c", probe],
                capture_output=True, text=True, timeout=180,
            )
            return result.returncode == 0
        except Exception:
            return False

    def _install_hi_class(self, force: bool = False) -> bool:
        """Build the vendored patched hi_class in place.

        The canonical source of truth is the vendored tree
        external/hi_class/hi_class: upstream hi_class @ 50f447c (merge of
        emiliobellini/hi_class PR #15) + hiclass_tep_native.patch +
        hiclass_tep_perturbation_closure.patch + cython/numpy compatibility
        fixes. Upstream history is unstable — the original submodule pin was
        force-pushed away and the canonical patches no longer apply to current
        upstream master — so cloning upstream is no longer attempted. The TEP
        patch files remain in external/patches/ as the authoritative record of
        the modifications.
        """
        print_status("\n📦 Building hi_class (Horndeski in CLASS) with TEP patches...", "PROCESS")

        try:
            # Check if already built: the pinned patched build must exist and
            # pass a live tep_mode computation. An importable but unpatched
            # classy is not sufficient (it lacks tep_mode and gravity_model=tep).
            if not force:
                if self._verify_patched_hi_class():
                    print_status("  ✓ Patched hi_class already built (tep_mode verified)", "SUCCESS")
                    return True
                print_status("  Patched hi_class build missing or fails tep_mode verification — building", "INFO")

            import subprocess
            import shutil

            hi_class_source = self.root_dir / "external" / "hi_class" / "hi_class"

            # Verify the vendored canonical source is present and patched
            if not (hi_class_source / "source" / "background.c").exists():
                print_status(f"  ✗ Vendored hi_class source missing: {hi_class_source}", "ERROR")
                print_status("    The repository ships hi_class as vendored files; restore the tree", "ERROR")
                return False
            if "tep_mode" not in (hi_class_source / "source" / "background.c").read_text():
                print_status("  ✗ Vendored hi_class source lacks tep_mode — tree is corrupted or reverted", "ERROR")
                return False
            if "gravity_model_smg == tep" not in (hi_class_source / "gravity_smg" / "gravity_functions_smg.c").read_text():
                print_status("  ✗ Vendored hi_class source lacks gravity_model=tep closure — tree is corrupted or reverted", "ERROR")
                return False
            print_status("  ✓ Vendored patched source verified (tep_mode + closure present)", "SUCCESS")
            print_status("    Canonical: upstream 50f447c + native + closure patches", "INFO")

            # Compatibility fixes (numpy/cython) are pre-applied in the vendored
            # tree; these replacements are idempotent no-ops retained as a safety net.
            classy_pyx = hi_class_source / "python" / "classy.pyx"
            if classy_pyx.exists():
                content = classy_pyx.read_text()
                content = content.replace("ctypedef np.float_t DTYPE_t", "ctypedef np.float64_t DTYPE_t")
                content = content.replace("ctypedef np.int_t DTYPE_i", "ctypedef np.int64_t DTYPE_i")
                classy_pyx.write_text(content)

            setup_py = hi_class_source / "python" / "setup.py"
            if setup_py.exists():
                content = setup_py.read_text()
                old_directive = "classy_ext.cython_directives = {'language_level': \"3\" if sys.version_info.major>=3 else \"2\"}"
                new_directive = '''# Fix Cython compatibility with newer versions
classy_ext.cython_directives = {'language_level': "3"}

# Use cythonize explicitly with proper options
from Cython.Build import cythonize
classy_ext = cythonize(
    classy_ext,
    compiler_directives={'language_level': "3"},
    force=True
)[0]'''
                if old_directive in content:
                    content = content.replace(old_directive, new_directive)
                    content = content.replace("import sys\nclassy_ext.cython_directives", "classy_ext.cython_directives")
                    setup_py.write_text(content)

            # Compile the C library in place
            print_status("  Compiling hi_class (this may take 2-5 minutes)...", "PROCESS")
            build_dir = hi_class_source / "build"
            if build_dir.exists():
                shutil.rmtree(build_dir)

            subprocess.run(["make", "clean"], cwd=hi_class_source, capture_output=True)
            result = subprocess.run(
                ["make", "libclass.a"],
                cwd=hi_class_source,
                capture_output=True,
                text=True,
                timeout=600,
            )
            if result.returncode != 0:
                print_status("  ✗ Make compilation failed", "ERROR")
                print_status(f"    Error: {result.stderr[:200]}", "ERROR")
                return False
            print_status("  ✓ C library built", "SUCCESS")

            # Install Python wrapper
            print_status("  Installing Python wrapper...", "PROCESS")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-e", ".", "--no-build-isolation"],
                cwd=hi_class_source / "python",
                capture_output=True,
                text=True,
                timeout=300,
            )
            if result.returncode != 0:
                print_status("  ✗ Python wrapper installation failed", "ERROR")
                print_status(f"    Error: {result.stderr[:200]}", "ERROR")
                return False

            # Ensure build products reside under hi_class/build/lib.* for Cobaya's classy loader
            py_build_libs = sorted((hi_class_source / "python" / "build").glob("lib.*"))
            if py_build_libs:
                target_build = hi_class_source / "build"
                target_build.mkdir(exist_ok=True)
                for bl in py_build_libs:
                    shutil.copytree(str(bl), str(target_build / bl.name), dirs_exist_ok=True)

            # Strict verification: live tep_mode computation from the pinned build
            if self._verify_patched_hi_class():
                print_status("  ✓ hi_class built and tep_mode computation verified", "SUCCESS")
                return True
            print_status("  ✗ Build completed but tep_mode verification failed", "ERROR")
            return False

        except subprocess.TimeoutExpired:
            print_status("  ✗ Installation timed out", "ERROR")
            return False
        except Exception as e:
            print_status(f"  ✗ Installation error: {e}", "ERROR")
            return False

if __name__ == "__main__":
    step = Step00bInstall()
    step.run()
