"""Combine matrix for UVA analysis"""
# Module import
import numpy as np
import nibabel as nib
import pandas as pd
import os

# Function import
from glob import glob
from os.path import join as opj
from os.path import abspath

# Custom import
import config

# Path setup
feat_dir = config.judg_feat_dir
rand_dir = config.mrs_rand_dir

# Output setup
# 1, Preference > similarity
# 2, Similarity > preference

for i in [1, 2]:
    ana_name = f"cope-{i}_con-judg_glx"
    ofn = f"{ana_name}_desc-4d_rej.nii"
    odir = opj(rand_dir, ana_name)
    oput = opj(odir, ofn)
    os.makedirs(odir, exist_ok=True)

    # Subject indexes
    df = pd.read_csv(config.subs_info_path, delimiter="\t")
    mrs_df = pd.read_csv('/media/paul/data/tyh_lab/projects/CS-MRI001/derivatives/mrsprep/scales/mrs-meta_fit_results-clean.csv')
    glu_df = mrs_df[mrs_df.name == "Glu"].reset_index()
    subs = glu_df.participant_id
    subs_bool = df["participant_id"].isin(subs)

    cope = f"cope{i}"
    fns = [f"{sub}_desc-{cope}-mean.nii.gz" for sub in subs]
    cope_paths = [opj(feat_dir, subs[i], fn) for i, fn in enumerate(fns)]

    # Loading images
    imgs = [nib.load(fdir) for fdir in cope_paths]
    img_datas = np.stack([img.dataobj for img in imgs], axis=-1)
    converted = nib.Nifti1Image(img_datas, imgs[0].affine, imgs[0].header)
    converted.to_filename(oput)
