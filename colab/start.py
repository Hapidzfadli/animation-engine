# colab exec -f colab/start.py : jalankan render terlepas dari kernel, log ke /content/render.log
import subprocess
job = open("/content/job.txt").read().split()   # <slug> <kualitas> [bagian]
cmd = ("mkdir -p /content/ae && cd /content/ae && tar xzf /content/ae.tgz "
       "&& sed -i 's/\\r$//' colab/*.sh && bash colab/remote_render.sh %s" % " ".join(job))
subprocess.Popen(["bash", "-c", cmd], stdout=open("/content/render.log", "w"),
                 stderr=subprocess.STDOUT, start_new_session=True)
print("dimulai")
