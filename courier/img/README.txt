# Reassemble libreelec-redbox-mini6-20261205.img.xz
cat libreelec-redbox-mini6-20261205.img.xz*.part-*' > libreelec-redbox-mini6-20261205.img.xz  # (in this folder: cat *.part-* > libreelec-redbox-mini6-20261205.img.xz)
sha256sum -c *.sha256
# then attach manually to release v1.0 (web UI) or: gh release upload v1.0 --clobber libreelec-redbox-mini6-20261205.img.xz
