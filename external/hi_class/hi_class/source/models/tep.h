#ifndef __TEP_H__
#define __TEP_H__

#include "common.h"

struct smg_tep_params {
    double alpha_eff;
    double phi_init;
    double B_phi_coeff;
    double screening_threshold;
    double beta;
};

/* Forward declaration for structures needed */
struct background;

int smg_tep_init(struct file_content * pfc, struct background *pba, struct smg_tep_params *params, ErrorMsg errmsg);

int smg_tep_gravity_functions(struct background *pba, double *pvecback, double *pvecgravity);

int smg_tep_background_evolution(struct background *pba, double * pvecback, double a, double *y, double *dy);

/* Internal helper functions */
double tep_alpha_M(struct background *pba, double phi, double phi_prime, double H);
double tep_alpha_T(struct background *pba, double phi, double phi_prime, double H);
double tep_alpha_B(struct background *pba, double phi, double phi_prime, double H, double H_prime);
double tep_alpha_K(struct background *pba, double phi, double phi_prime, double H);

double tep_f_B_coupling(double phi, double X, struct smg_tep_params params);
double tep_f_K_coupling(double phi, double X, struct smg_tep_params params);
double tep_screening_factor(double phi, struct smg_tep_params params);

#endif
