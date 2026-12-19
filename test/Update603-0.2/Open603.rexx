/* Update603 / DOpus 4.18.44 */
parse arg drawer
drawer=strip(drawer)
if left(drawer,1)='"' & right(drawer,1)='"' then drawer=substr(drawer,2,length(drawer)-2)
if drawer='' | pos('"',drawer)>0 then exit 10
port='DOPUS.1'
if ~show('P',port) then exit 5
address value port
'ScanDir "'drawer'"'
if rc~=0 then exit 10
'DOpusToFront'
exit 0
