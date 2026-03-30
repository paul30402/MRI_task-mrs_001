"""Path & analysis configuration file"""
import os
from glob import glob
from os.path import join as opj
from os.path import abspath as absp

# Analysis Path
bids_dir = absp("../../../")
code_dir = opj(bids_dir, "code", "first")
subs_info_path = opj(bids_dir, "participant.tsv")
ana_dir = opj(bids_dir, "derivatives")
first_dir = opj(ana_dir, "UVA", "first-level")
second_dir = opj(ana_dir, "UVA", "second-level")

# Judgment directories
judg_first_dir = opj(first_dir, "judgment")
judg_event_dir = opj(judg_first_dir, "01-event")
judg_fsf_ind = opj(judg_first_dir, "02-fsf")
judg_feat_dir = opj(judg_first_dir, "03-Feat")

# Second level
mrs_sec_dir = opj(second_dir, "judgment_MRS")
mrs_proc_dir = opj(mrs_sec_dir, "01-palm_mat")
mrs_rand_dir =  opj(mrs_sec_dir, "02-palm_result")
mrs_plot_dir =  opj(mrs_sec_dir, "03-visualization")

# Standard template from Templateflow
mask_n = "tpl-MNI152NLin2009cAsym"
mask_dir = opj(ana_dir, mask_n)
mask_path = opj(mask_dir, f"{mask_n}_res-02_desc-brain_mask.nii")

# Palm path
palm_path = "/home/paul/Documents/programs/PALM/palm"

# Reject subjects
mov_subs = ["sub-033", "sub-035", "sub-056"]
rej_sub = ["sub-002", "sub-005", "sub-009", "sub-010", "sub-012", "sub-013",
           "sub-018", "sub-022", "sub-029", "sub-031", "sub-032", "sub-033",
           "sub-035", "sub-040", "sub-041", "sub-044", "sub-050", "sub-052",
           "sub-056" ]
