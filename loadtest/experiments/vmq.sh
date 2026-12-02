# On the generator VM: the runs in /tmp/exp/queue, one after the other, with 10 s of cool-down after each.
for f in /tmp/exp/queue/*.json; do
  /opt/locust/bin/python /tmp/exp/openloop.py "$f" > "${f%.json}.log" 2>&1
  sleep 10
done
touch /tmp/exp/DONE
