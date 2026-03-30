"""Create a combine MRS location heat plot"""
import nibabel as nib
import numpy as np
import os
from os.path import join as opj
import pickle as p
import pandas as pd
from glob import glob

wk_dir = "/media/paul/data/tyh_lab/projects/CS-MRI001"
mrs_dir = opj(wk_dir, "derivatives/mrsprep")
scale_dir = opj(mrs_dir , "scales")
vox_dir = opj(mrs_dir , "mrs_preliminary/vox")
mrs_loc_dir = opj(mrs_dir , "mrs_preliminary/mrs_loc")
mrs_path = opj(scale_dir, "mrs_results.p")

subs_vox_path = sorted(glob(opj(vox_dir , "sub-*_vox.nii.gz")))
sum_mat = np.stack([nib.load(spath).get_fdata() for spath in subs_vox_path])
tot_mat = np.sum(sum_mat, axis=0)
total = np.count_nonzero(sum_mat == 1)

img = nib.load(subs_vox_path[0])
affine_hdr = img.affine
n_subs = len(subs_vox_path)
avg_vox_size = total/n_subs

overlap = np.count_nonzero(tot_mat>=(n_subs-2))
ov100 = overlap/(avg_vox_size)*100
print(f"Completely overlap voxels{ov100}")
print(f" {ov100} % voxel overlap across all subjects")

for per in [0.95, 0.9, 0.8, 0.7, 0.6]:
    # Per overlap
    per_sub = n_subs*per
    overlap = np.count_nonzero(tot_mat>=per_sub)
    ov_per = overlap/(avg_vox_size)*100
    print(f" {ov_per} % voxel overlap across {per} % subjects")


from nilearn import datasets, plotting
mni_dataset = datasets.load_mni152_template()

# Total map
odir = opj(vox_dir , "grp-001_mrs-voxel_desc-combine-overlap-map.nii.gz")
fig_path =  opj(mrs_loc_dir, "mrs-voxel_desc-combine-overlap-map.png")

p100_mat = tot_mat.astype(np.float32)
combine_img = nib.Nifti1Image(p100_mat, affine_hdr)
nib.save(combine_img, odir)
fig = plotting.plot_stat_map(combine_img, bg_img=mni_dataset, draw_cross=False)
fig.savefig(fig_path, dpi=300)

# Overlap map
hov = n_subs-2
odir = opj(vox_dir , f"grp-002_mrs-voxel_subs-{hov}_desc-overlap-map.nii.gz")

hov_mask_mat = tot_mat >= hov
hov_mask_mat = hov_mask_mat.astype(np.float32)
high_ov_img = nib.Nifti1Image(hov_mask_mat, affine_hdr)
nib.save(high_ov_img, odir)

# high overlap map
p60 = int(n_subs*0.6)
odir = opj(vox_dir , f"grp-003_mrs-voxel_per-{p60}_desc-overlap-map.nii.gz")

p60_mask_mat = tot_mat >= p60
p60_mask_mat = p60_mask_mat.astype(np.float32)
p60_ov_img = nib.Nifti1Image(p60_mask_mat, affine_hdr)
nib.save(p60_ov_img, odir)

# combine visualization
all_mat = p100_mat.astype(bool).astype(int)
ho_mat = hov_mask_mat.astype(bool).astype(int)
p60_mat = p60_mask_mat.astype(bool).astype(int)
sum_mat = np.stack([all_mat, ho_mat, p60_mat]).sum(axis=0).astype(float)
sum_img = nib.Nifti1Image(sum_mat, affine_hdr)
fig_path =  opj(mrs_loc_dir, "mrs-voxel_per-95-60-0_desc-overlap-map.png")
fig = plotting.plot_stat_map(sum_img, bg_img=mni_dataset, draw_cross=False)
fig.savefig(fig_path, dpi=300)
