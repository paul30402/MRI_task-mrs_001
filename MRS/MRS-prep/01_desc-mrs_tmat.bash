""" Voxel matching conversion
Converting spectrum processed T1 & voxel

note: sub-026 has issues align drop to lower conversion
"""
# Loop version of the MRS voxel graph
#anapath=/media/paul/data/tyh_lab/projects/CS-MRI001
for i in 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50
do
sub="sub-0$i"
prep=${anapath}/derivatives/mrsprep/mrs_preliminary
odir=${anapath}/derivatives/mrsprep/${sub}
refimg=${anapath}/${sub}/anat/${sub}_T1w.nii.gz
stand=/usr/local/fsl/data/standard/MNI152_T1_1mm.nii.gz

# Transformed to Standard space
flirt -in $odir/T1.nii.gz \
      -ref $stand \
      -dof 12 \
      -out $odir/T1toMINlin \
      -omat $odir/T1toMNIlin.mat

flirt -in $odir/voxel_mask.nii.gz \
      -ref $stand \
      -out $odir/voxel_mask_toMIN \
      -init $odir/T1toMNIlin.mat \
      -applyxfm

cp $odir/voxel_mask_toMIN.nii.gz $prep/vox/${sub}_vox.nii.gz

# Transformed data to visualized subject level
flirt -in $odir/T1.nii.gz \
      -ref $refimg  \
      -out $odir/T1_trans \
      -omat $odir/T12ori.mat -dof 6

flirt -in $odir/voxel_mask.nii.gz \
      -ref $refimg \
      -out $odir/voxel_mask_ori \
      -init $odir/T12ori.mat \
      -applyxfm

done

# Need to map it first
"""
for i in 26
do
sub="sub-0$i"
anapath=/media/paul/data/tyh_lab/projects/CS-MRI001
prep=${anapath}/derivatives/mrsprep/mrs_preliminary
odir=${anapath}/derivatives/mrsprep/${sub}
refimg=${anapath}/${sub}/anat/${sub}_T1w.nii.gz
stand=/usr/local/fsl/data/standard/MNI152_T1_1mm.nii.gz

# copy
#cp $odir/mrs_loc.png $prep/mrs_loc/${sub}_mrs_loc.png
cp $odir/tarquin-result.png $prep/results/${sub}_result.png
cp $odir/preprocessing.png $prep/prep/${sub}_preprocessing.png

# Aligned subject's voxel map to standard space
flirt -in $odir/T1.nii.gz \
      -ref $stand \
      -dof 6 \
      -interp spline \
      -out $odir/T1toMINlin \
      -omat $odir/T1toMNIlin.mat

flirt -in $odir/voxel_mask.nii.gz \
      -ref $stand \
      -out $odir/voxel_mask_toMIN \
      -init $odir/T1toMNIlin.mat \
      -applyxfm
cp $odir/voxel_mask_toMIN.nii.gz $prep/vox/${sub}_vox.nii.gz
done
"""
