# Module import
import os
import pandas as pd
import numpy as np
import nibabel as nib

# Function import
from glob import glob
from os.path import join as opj
from os.path import abspath
from atlasreader import create_output

# Custom import
import config

def rm_co_under(line):
    new_line = " ".join(line.split("_"))
    new_line = "\n".join(new_line.split("; "))
    return new_line

def rm_per_aal(line):
    print(line)
    # % is first object
    regions = line.split("\n")
    regions = [" ".join(r.split(" ")) for r in regions]
    regions_lines = []
    print(regions)
    print(regions_lines)
    for r in regions:
        region_words = r.split(" ")
        #print(region_words)
        if region_words[-1] == "L":
            words = ["Left"] + region_words[:-1]
        elif region_words[-1] == "R":
            words = ["Right"] + region_words[:-1]
        else:
            words = region_words
        new_word = " ".join(words)
        regions_lines.append(new_word)

    new_line = "\n".join(regions_lines)
    return new_line

def split_aal(line):
    regions = line.split("\n")
    regions = [" ".join(r.split(" ")) for r in regions]
    regions_lines = []
    hem_lines = []
    #print(regions)
    #print(regions_lines)

    for r in regions:
        region_words = r.split(" ")
        #print(region_words)
        if region_words[-1] == "L":
            hem = region_words[-1]
            words = region_words[:-1]
        elif region_words[-1] == "R":
            hem = region_words[-1]
            words = region_words[:-1]
        else:
            words = region_words
            hem= "n/a"
        new_word = " ".join(words)
        regions_lines.append(new_word)
        hem_lines.append(hem)
    #print(regions_lines)
    new_line = "\n".join(regions_lines)
    hem_line = "\n".join(hem_lines)
    return (hem_line, new_line)

def hem_peak_aal(line):
    # % is first object
    region_word = line.split(" ")
    #print(region_words)
    if region_word[-1] == "L":
        word = region_word[:-1]
        hem = region_word[-1]
    elif region_word[-1] == "R":
        word = region_word[:-1]
        hem = region_word[-1]
    else:
        word = region_word
        hem = "n/a"

    new_word = " ".join(word)
    return (hem, new_word)

def peak_aal(line):
    # % is first object
    region_word = line.split(" ")
    new_word = " ".join(region_word)
    return new_word

def clean_output(res_title, out_dir):
    """Clean out output atlaste for publication
    """
    odir = opj(out_dir, res_title)
    types = ["peak", "cluster"]
    value_ns = ["peak_value", "cluster_mean"]

    for i in range(2):
        op_fn = f"atlasreader_{types[i]}s.csv"
        pub_fn = f"{res_title}_{types[i]}.csv"
        opath = opj(odir, op_fn)
        pub_opath = opj(odir, pub_fn)
        # create removing semi-colum and underscores
        if os.path.exists(opath):
            df = pd.read_csv(opath)
            new_ho = [rm_co_under(row.harvard_oxford) for ri, row in df.iterrows()]
            new_dk = [rm_co_under(row.desikan_killiany) for ri, row in df.iterrows()]
            new_aal = [rm_co_under(row.aal) for ri, row in df.iterrows()]

            if types[i] == "cluster":
                aal_ns = [split_aal(row) for row in new_aal]
                hem_n = [hemi for hemi, aal_n in aal_ns]
                new_aal_n = [aal_n for hemi, aal_n in aal_ns]
            else:
                new_ns = [hem_peak_aal(row) for row in new_aal]
                new_aal_n = [hemi for aal_n, hemi in new_ns ]
                hem_n = [aal_n for aal_n, hemi in new_ns ]
            # Reassign output
            df[value_ns[i]] = np.round(df[value_ns[i]], 2)
            df["harvard_oxford"] = new_ho
            df["aal"] = new_aal
            df["desikan_killiany"] = new_dk
            df["Anatomical label"] = new_aal_n
            df["Hemisphere"] = hem_n
            df["X"] = df["peak_x"]
            df["Y"]= df["peak_y"]
            df["Z"]= df["peak_z"]

            # Output column
            col = ["Anatomical label", "Hemisphere",
                    "X", "Y", "Z",
                    value_ns[i],  "volume_mm"]
            pub_tab = df[col]

            # Save out atleast
            df.to_csv(opath, index=False)
            pub_tab.to_csv(pub_opath, index=False)
        else:
            print(f"{res_title} does not have any cluster.")
            pass

def gene_thres_stat(res_title, out_dir, pmap_path, tmap_path,
    ce=1, vt=5.4, save_thresh_map=True):
    """Generate threshold maps and statistics
    args:
        res_title : string, results title.
        out_dir : file directory for output.
        pmap_path : P value nifiti file path.
        tmap_path : T value nifiti file path.
        ce : Cluster extention size
        vt : voxel T threshold
        save_thres_path : Default True, save out thresholded t map.

    """
    # cluster definition
    clus_ext = ce
    vox_thres = vt
    #thres = -np.log10(thres)

    # Output mask paths
    odir = opj(out_dir, res_title)
    opath =  opj(odir, f"{res_title}_masked.nii.gz")
    mask_opath = opj(odir, f"{res_title}_rois.nii.gz")
    os.makedirs(odir, exist_ok=True)

    # Create threshold img
    pmap = nib.load(pmap_path)
    thres_masked = pmap.get_fdata() > vox_thres

    # Masked
    tmap = nib.load(tmap_path).get_fdata()
    tmap[~thres_masked] = 0
    masked_img = nib.Nifti1Image(tmap, pmap.affine)

    # Saveout img
    if save_thresh_map:
        nib.save(masked_img, opath)

    # Create threshold
    try:
        cluster_img = create_output(masked_img,
                    cluster_extent = clus_ext,
                    voxel_thresh = vox_thres,
                    direction = "pos",
                    outdir = odir)
        nib.save(cluster_img, mask_opath)
    except AttributeError as e:
        print(f"Attriubtion caught: {e}")

# Path configuration
res_path = config.judg_rand_dir
plot_path = config.judg_plot_dir

# Results visualization configuration
# Preference and similarity
cond = "cope-3v4_con-judg"
vox_corr = "vox"
res_tit1 = "preference-similarity"
res_tit2 = "similarity-preference"
res_tits = [res_tit1, res_tit2]
corrs = ["cfwep", "uncp"]
ps =  [0.05, 0.01]
cluster = [10, 100]

for i, res_tit in enumerate(res_tits):
    ci = i+1
    for corr, p, c in zip(corrs, ps, cluster):
        # Path configuration for each contrast
        thr = -np.log10(p)
        con_dir = opj(res_path, cond)
        odir = opj(plot_path, cond, corr)

        pmap_path = opj(con_dir, f"{cond}_{vox_corr}_tstat_{corr}_c{ci}.nii")
        tmap_path = opj(con_dir, f"{cond}_{vox_corr}_tstat_c{ci}.nii" )

        # Atlas contrast name
        res_tit_add = f"{res_tit}_{corr}_clus-{c}"

        print(f"\n{res_tit} and {corr}:")
        # Run atlastreader to create AAL output
        gene_thres_stat(res_tit_add, odir, pmap_path, tmap_path, ce=c, vt=thr)

        # Clean up the output files for publication
        clean_output(res_tit_add, odir)
