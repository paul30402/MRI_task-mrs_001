# coding: utf-8
import numpy as np
import matplotlib.pyplot as plt
import pickle as p
from os.path import join as opj
import pandas as pd
from plotnine import *

mdir = "/media/paul/data/tyh_lab/projects/CS-MRI001/derivatives/mrsprep"
df = pd.read_csv(opj(mdir, "scales", "mrs-meta_fit_results.csv"))
rej_sub = ["sub-005", "sub-009", "sub-029", "sub-032", "sub-041", "sub-044", "sub-052"]
rej_bool = df.participant_id.isin(rej_sub)
rej_sub_vis_df = df[rej_bool].reset_index(drop=True)
rej_sub_vis_df["reject_citeria"] = "visual_fit_check"
df = df[~rej_bool].reset_index(drop=True)

rej_sub_bad_value = np.unique(df[df.concentration == 0].participant_id)
# ['sub-002', 'sub-010', 'sub-012', 'sub-013', 'sub-018', 'sub-022',
#       'sub-031', 'sub-040', 'sub-050', 'sub-056']
zero_bool = df.participant_id.isin(rej_sub_bad_value)
rej_sub_zero_df = df[zero_bool].reset_index(drop=True)
rej_sub_zero_df["reject_citeria"] = "zero_val_fit"
rej_df = pd.concat([rej_sub_vis_df, rej_sub_zero_df]).reset_index(drop=True)
rej_df.to_csv(opj(mdir, "scales", "mrs-meta_fit_results-rejected.csv"), index=False)

# visualised clean data
clean_df = df[~zero_bool].reset_index(drop=True)
clean_df.to_csv(opj(mdir, "scales", "mrs-meta_fit_results-clean.csv"), index=False)

clean_df = clean_df[["participant_id", "name", "concentration", "sd"]]
p = (ggplot(clean_df, aes("name", "concentration"))
     + geom_violin(clean_df)
     + geom_point(aes(fill="factor(participant_id)"),size = 2)
     + xlab("")
     + ylab("Concentration"))
p
opath = opj(mdir, "mrs_preliminary", "results")
p.save(opj(opath, "grp-001_desc-vio-avg_clean.png"), dpi=300)


gaba_df = df[df.name == "GABA"].reset_index(drop=True)
gln_df = df[df.name == "Gln"].reset_index(drop=True)
glu_df = df[df.name == "Glu"].reset_index(drop=True)
glx_df = df[df.name == "Glx"].reset_index(drop=True)
