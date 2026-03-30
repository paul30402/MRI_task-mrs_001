# coding: utf-8
import pickle as p
from os.path import join as opj
from glob import glob
import pandas as pd

subj_dir= "/media/paul/mdd_plus/tyh_lab/projects/CS-MRI001/"
mdir = opj(subj_dir, "derivatives", "mrsprep")
mrs_dir = opj(mdir, "*", "tarquin-fitting-output.pkl")
mrs_dirs = sorted(glob(mrs_dir))
subs = [ d.split("/")[-2] for d in mrs_dirs]
#subs = ["sub-005", "sub-006"]
updf = []

for i, sid in enumerate(subs):

    results = p.load(open(mrs_dirs[i], "rb"))
    #keys = results["metabolite_fits"].keys()
    keys = ["Glx", "TNAA", "TCho", "TCr", "Glu", "Ins"]
    for k in keys:
        dic = results["metabolite_fits"][k].copy()
        dic.update({"name":k, "subject_id":sid})
        dic.update(results["quality"])
        updf.append(dic)

f = open(opj(mdir, "scales", "mrs_results.p"), "wb")
p.dump(updf, f)
f.close()

df = pd.DataFrame(updf)
df.to_csv(opj(mdir, "scales", "mrs_results.csv"),index=False)
