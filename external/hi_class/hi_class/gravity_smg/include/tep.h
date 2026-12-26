/**
 * @file tep.h
 * @brief Header file for TEP model in hi_class
 */

#ifndef __TEP_H__
#define __TEP_H__

#include "common.h"

/* File-scope forward declaration so that prototypes below use the same
 * tag as the definition in gravity_models_smg.h regardless of include
 * order (tep.h is pulled in via background.h). */
struct G_functions_and_derivs;

/**
 * @brief TEP model parameters structure
 */
struct smg_tep_params {
    double alpha_eff;           /**< TEP clock-sector coupling (~1e6) */
    double phi_init;          /**< Initial scalar field value */
    double B_phi_coeff;       /**< Disformal coupling coefficient */
    double screening_threshold; /**< Critical density (20 g/cm^3 in Planck units) */
    double beta;              /**< Conformal coupling strength */
};

/* Function prototypes */
int smg_tep_init(struct background *pba, struct smg_tep_params *params);
int smg_tep_get_alphas(struct background *pba, double a, double *pvecback, double delta_M2);
int smg_tep_get_Gs(struct background *pba, double *pvecback, double U_phiphi, struct G_functions_and_derivs *pgf);

#endif /* __TEP_H__ */
