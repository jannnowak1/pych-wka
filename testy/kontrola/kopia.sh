# kontrola zamrożonej kopii: można dalej pisać; wynik w /tmp/kontr.txt
K=/home/claude/kopia; rm -rf $K; mkdir -p $K; cd /home/claude/pychowka
for f in *; do case $f in *.png|film) ;; index.html|*.mjs) cp $f $K/;; *) ln -s $PWD/$f $K/$f;; esac; done
rm -f $K/kontrola.sh; sed "s#cd /home/claude/pychowka#cd $K#" kontrola.sh > $K/kontrola.sh
rm -f /tmp/kontr.txt; cd $K; bash kontrola.sh > /tmp/kontr.tmp 2>&1; mv /tmp/kontr.tmp /tmp/kontr.txt
