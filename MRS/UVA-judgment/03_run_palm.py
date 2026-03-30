# Function import
import os
from os.path import join as opj

# Custom import
from func_mat import mat2palmtxt, palm
import config

# Excution configuration file
n_perm = 500
approx_bool = True
run_perm =True

# Input file matrix
palm_dir = config.mrs_rand_dir
mat_fdir = config.mrs_proc_dir

# Path set up
for mrs_p in ["glx", "glu"]:
    for i in [2]:
        ana_n = f"cope-{i}_con-judg_{mrs_p}"
        mat_dir = opj(mat_fdir, ana_n)
        mat_opath = opj(mat_fdir, ana_n, f"{ana_n}.txt")

        # Generate matrix path
        os.makedirs(mat_dir, exist_ok=True)

        # Text Palm matrix input
        input = ["-i", opj(palm_dir, ana_n, f"{ana_n}_desc-4d_rej.nii")]
        mask = ["-m", config.mask_path]
        oput = ["-o", opj(palm_dir, ana_n, ana_n)]
        design = ["-d", opj(mat_fdir, ana_n, f"{ana_n}.mat")]
        contrast = ["-t", opj(mat_fdir, ana_n, f"{ana_n}.con")]
        num_perm = ["-n", str(n_perm)]
        approx = ["-accel", "tail"]
        added = [[t] for t in ["-logp", "-ise", "-quiet"]]

        mat_file = [input, mask, oput, design, contrast,
            num_perm] + added

        if approx_bool:
            mat_file = [input, mask, oput, design, contrast,
                num_perm, approx] + added

        # Generate palm text file
        mat2palmtxt(mat_opath, mat_file)

        # Excute Palm
        if run_perm:
            palm(mat_opath)
