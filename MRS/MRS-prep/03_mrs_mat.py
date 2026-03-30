import pandas as pd
import pickle as pick
from os.path import join as opj
from glob import glob

subj_dir= "/media/paul/data/tyh_lab/projects/CS-MRI001/"
mdir = opj(subj_dir, "derivatives", "mrsprep")
mrs_dir = opj(mdir, "*", "tarquin-fitting-output.pkl")
mrs_dirs = sorted(glob(mrs_dir))
subs = [d.split("/")[-2] for d in mrs_dirs]
updf = []

for i, sid in enumerate(subs):
    results = pick.load(open(mrs_dirs[i], "rb"))
    #keys = results["metabolite_fits"].keys()
    keys = ["Glx", "Glu", "Gln", "GABA", "TNAA", "TCho", "TCr", "Ins"]
    for k in keys:
        dic = {"participant_id":sid, "name":k}
        dic.update(results["metabolite_fits"][k].copy())
        dic.update(results["quality"])
        dic = {"_".join(k.split(" ")):v for (k, v) in dic.items()} # reassigned space value
        updf.append(dic)

# Save it out as pickle
#f = open(opj(mdir, "scales", "mrs_results.p"), "wb")
#p.dump(updf, f)
#f.close()
df = pd.DataFrame(updf)
keys_value = ['concentration', 'sd', 'Metab_FWHM_(PPM)','Metab_FWHM_(Hz)', 'SNR_residual', 'SNR_max', 'Q']

for k in keys_value:
    df[k] = df[k].astype(float)

df.to_csv(opj(mdir, "scales", "mrs-meta_fit_results.csv"), index=False)

#glu_mat = np.stack(gaba_df[gaba_df.name == "Glu"].fit_mat)
#gln_mat = np.stack(gaba_df[gaba_df.name == "Gln"].fit_mat)
#gaba_mat = np.stack(gaba_df[gaba_df.name == "GABA"].fit_mat)

tf_df = []
for i, sid in enumerate(subs):
    results = p.load(open(mrs_dirs[i], "rb"))
    #keys = results["metabolite_fits"].keys()
    keys = ["Glu", "Gln", "GABA"]
    for k in keys:
        dic = {"fit_mat": results["plots"]['metabolites'][k].copy()}
        dic.update({"name":k, "subject_id":sid})
        tf_df.append(dic)
gaba_df = pd.DataFrame(tf_df)
gaba_df.to_pickle(opj(mdir, "scales", "mrs-meta_fit_time_series.p"))
