anapath=/media/paul/mdd_plus/tyh_lab/projects/CS-MRI001
sub=sub-013
prep=${anapath}/derivatives/mrsprep/mrs_preliminary
odir=${anapath}/derivatives/mrsprep/${sub}
refimg=${anapath}/${sub}/anat/${sub}_T1w.nii.gz
stand=/home/paul/programs/fsl/data/standard/MNI152_T1_1mm.nii.gz

# Transformed data to visualized subject level
#flirt -in $odir/T1.nii.gz -ref $refimg -out $odir/T1_trans \
#      -omat $odir/T12ori.mat -dof 6

#flirt -in $odir/voxel_mask.nii.gz -ref $refimg \
#      -out $odir/voxel_mask_ori -init $odir/T12ori.mat \
#      -applyxfm

#sub=sub-009
#cp $odir/mrs_loc.png $prep/mrs_loc/${sub}_mrs_loc.png
#cp $odir/tarquin-result.png $prep/results/${sub}_result.png
#cp $odir/preprocessing.png $prep/prep/${sub}_preprocessing.png

# Aligned subject's voxel map to standard space
flirt -in $odir/T1.nii.gz \
      -ref $stand \
      -dof 12 \
      -out $odir/T1toMINlin \
      -omat $odir/T1toMNIlin.mat

flirt -in $odir/voxel_mask.nii.gz \
      -ref $stand \
      -out $odir/voxel_mask_toMIN -init $odir/T1toMNIlin.mat \
      -applyxfm

cp $odir/voxel_mask_toMIN.nii.gz $prep/vox/${sub}_vox.nii.gz
