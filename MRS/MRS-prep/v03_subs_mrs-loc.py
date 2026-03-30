"""Create a subjects MRS location heat plot"""
import nibabel as nib
import numpy as np
import os
from os.path import join as opj
import pickle as p
import pandas as pd
from glob import glob
from nilearn import datasets, plotting

wk_dir = "/media/paul/data/tyh_lab/projects/CS-MRI001"
mrs_dir = opj(wk_dir, "derivatives/mrsprep")
scale_dir = opj(mrs_dir , "scales")
vox_dir = opj(mrs_dir , "mrs_preliminary/vox")
mrs_loc_dir = opj(mrs_dir , "mrs_preliminary/mrs_loc")

subs_vox_path = sorted(glob(opj(vox_dir , "sub-*_vox.nii.gz")))

mni_dataset = datasets.load_mni152_template()
img = nib.load(subs_vox_path[0])
affine_hdr = img.affine

for spath in subs_vox_path[25:27]:
    sub = os.path.basename(spath).split("_")[0]
    fig_path = opj(mrs_loc_dir, f"{sub}_mrs_loc.png")
    mat = nib.load(spath).get_fdata()
    mask_mat = mat > 0
    mask_img = nib.Nifti1Image(mask_mat.astype(np.float32), affine_hdr)
    fig = plotting.plot_stat_map(mask_img, bg_img=mni_dataset,
                           draw_cross=False, colorbar=False)
    fig.savefig(fig_path, dpi=300)
