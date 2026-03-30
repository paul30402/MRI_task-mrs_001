"""Generate paired group comparison design file .mat  and contrast file .con file

1. Path setup
2. Reject subjects
3. Construct Matrix values
4. Construct contrast values

Output files:
    Design : .mat file
    Contrast : .con file

    Contrast 1: Preference contrast similarity.
    Contrast 2: Similarity contrast Preference.
"""

# Module import
import os
import pandas as pd
import numpy as np

# Function import
from os.path import join as opj

# Custom import
import config
from func_mat import mat2txt

# Analysis Names
for i in [1, 2]:
    ana_n = f"cope-{i}_con-judg_glu"

    df = pd.read_csv(config.subs_info_path, delimiter='\t')
    subs = df.participant_id.to_list()
    mrs_df = pd.read_csv('/media/paul/data/tyh_lab/projects/CS-MRI001/derivatives/mrsprep/scales/mrs-meta_fit_results-clean.csv')
    glu_df = mrs_df[mrs_df.name == "Glu"].reset_index()
    glx_df = mrs_df[mrs_df.name == "Glx"].reset_index()

    # Path
    odir = opj(config.mrs_proc_dir, ana_n)
    os.makedirs(odir, exist_ok=True)
    mat_path = opj(odir, f"{ana_n}.mat")
    con_path = opj(odir, f"{ana_n}.con")

    ## 2. Match up
    # Load subject matrix
    subs = glu_df.participant_id.to_list()
    glu = glu_df["concentration"]
    subs_bool = df["participant_id"].isin(glu_df.participant_id)
    age = df[subs_bool].reset_index()["Age"]
    sex = df[subs_bool].reset_index()["Sex"].to_list()
    female_bool = df[subs_bool].reset_index()["Sex"] == "F"
    sex = female_bool.astype(int)

    # demean
    glu = (glu-glu.mean()).to_list()
    age = (age-age.mean()).to_list()
    sex = (sex-sex.mean()).to_list()

    ## 3. Construct Matrix values
    # Mat file gene
    sub_mat = []
    sub_mat = [[1] for i in subs]

    for i in range(len(sub_mat)):
        sub_mat[i].append(glu[i])
        sub_mat[i].append(age[i])
        sub_mat[i].append(sex[i])

    # Condition 1
    mat = np.array(sub_mat)

    # Write out matrix vest files
    mat2txt(mat, mat_path)

    ## 4. Construct contrast values
    # Contrast file Genes
    c00 = [1, 0, 0, 0]
    c01 = [0, 1, 0, 0]
    c02 = [0, -1, 0, 0]
    con = np.array([c00, c01, c02])

    # Write out contrast vest files
    mat2txt(con, con_path)
