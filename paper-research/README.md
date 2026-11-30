# Editable 11-page conference manuscript

Ali Al-Bustami, University of Michigan–Dearborn, is the student author. Prof. Jaerock Kwon is the thesis advisor.

With Tectonic 0.17.0 and a populated TeX cache, run the following from this folder. Supply the official CoRL 2026 style file (SHA-256 `62f38cd8df7ad718796617595c8230da136fc83ea1d7e1ba80084113409ec957`). The style is obtained separately from the conference. The build checks its digest and compares compiler diagnostics before returning the PDF. [Official CoRL author materials](https://2026.corl.org/contributions/instruction-for-authors)

~~~sh
python3 build.py /path/to/corl_2026.sty /tmp/navwitness-research-proof
~~~

The reviewed PDF SHA-256 is `030396310f522710203c1521891ab924e76554c6b6139c023254dab8c29dad9f`. The typeset figure inputs include four native views on project-authored fixtures and two previously published ReplicaCAD camera images. The remaining charts use numerical data and Times-family type. Follow the source-specific terms when using these and the camera film. [Rights and credits](RESEARCH-NOTICE.md) · [Matterport academic agreement](https://kaldir.vc.cit.tum.de/matterport/MP_TOS.pdf)
