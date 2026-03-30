"""Make confound files from fmriprep output.

- WM
- CSF
- Cosines
- Head motion
- tCompCor

@author: Niall Duncan
"""

import os
import pandas as pd

data_dir = "/media/niall/study_data2/tyh-colour-pilot2/derivatives/output/sub-01/func"
out_dir = "/media/niall/study_data2/tyh-colour-pilot2/derivatives/colour-task/onsets"

# Singleband
in_file = os.path.join(data_dir,
                       "sub-01_task-colour_acq-singleband_desc-confounds_timeseries.tsv")
out_file = os.path.join(out_dir, "singleband_confounds.tsv")
columns = ["csf", "white_matter", "tcompcor", "cosine00", "cosine01", "cosine02",
           "cosine03", "non_steady_state_outlier00", "non_steady_state_outlier01",
           "trans_x", "trans_x_derivative1", "trans_x_power2", "trans_x_derivative1_power2",
           "trans_y", "trans_y_derivative1", "trans_y_derivative1_power2", "trans_y_power2",
           "trans_z", "trans_z_derivative1", "trans_z_derivative1_power2", "trans_z_power2",
           "rot_x", "rot_x_derivative1", "rot_x_power2", "rot_x_derivative1_power2",
           "rot_y", "rot_y_derivative1", "rot_y_power2", "rot_y_derivative1_power2",
           "rot_z", "rot_z_derivative1","rot_z_derivative1_power2", "rot_z_power2"]

df = pd.read_csv(in_file, delimiter="\t")
regs = df.loc[:, columns]
regs.to_csv(out_file, sep="\t", index=False, header=False)

# Multiband
in_file = os.path.join(data_dir,
                       "sub-01_task-colour_acq-multiband_desc-confounds_timeseries.tsv")
out_file = os.path.join(out_dir, "multiband_confounds.tsv")
columns = ["csf", "white_matter", "tcompcor", "cosine00", "cosine01", "cosine02",
           "cosine03", "non_steady_state_outlier00",
           "trans_x", "trans_x_derivative1", "trans_x_power2", "trans_x_derivative1_power2",
           "trans_y", "trans_y_derivative1", "trans_y_derivative1_power2", "trans_y_power2",
           "trans_z", "trans_z_derivative1", "trans_z_derivative1_power2", "trans_z_power2",
           "rot_x", "rot_x_derivative1", "rot_x_power2", "rot_x_derivative1_power2",
           "rot_y", "rot_y_derivative1", "rot_y_power2", "rot_y_derivative1_power2",
           "rot_z", "rot_z_derivative1","rot_z_derivative1_power2", "rot_z_power2"]

df = pd.read_csv(in_file, delimiter="\t")
regs = df.loc[:, columns]
regs.to_csv(out_file, sep="\t", index=False, header=False)

# Rest
in_file = os.path.join(data_dir,
                       "sub-01_task-rest_desc-confounds_timeseries.tsv")
out_file = os.path.join(out_dir, "rest_confounds.tsv")
columns = ["global_signal","global_signal_derivative1","global_signal_derivative1_power2",
           "global_signal_power2","csf", "white_matter", "tcompcor", "cosine00", "cosine01", "cosine02",
           "cosine03", "trans_x", "trans_x_derivative1", "trans_x_power2", "trans_x_derivative1_power2",
           "trans_y", "trans_y_derivative1", "trans_y_derivative1_power2", "trans_y_power2",
           "trans_z", "trans_z_derivative1", "trans_z_derivative1_power2", "trans_z_power2",
           "rot_x", "rot_x_derivative1", "rot_x_power2", "rot_x_derivative1_power2",
           "rot_y", "rot_y_derivative1", "rot_y_power2", "rot_y_derivative1_power2",
           "rot_z", "rot_z_derivative1","rot_z_derivative1_power2", "rot_z_power2"]

df = pd.read_csv(in_file, delimiter="\t")
regs = df.loc[:, columns]
regs.to_csv(out_file, sep="\t", index=False, header=False)
