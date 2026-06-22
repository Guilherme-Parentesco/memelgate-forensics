import hashlib, sys

timestamps = ['1758495226', '1758585623',
'1758586202', '1758586801', '1758587401',
'1758588001', '1758588601','1758589201']
n = 0
try:
    with open("wordlist.txt",'w') as wl:
        with open("seed_chain.txt", 'r') as sc:
            for line in sc:
                line = line.strip()
                for ts in timestamps:
                    pw = hashlib.sha256(str(line + ts).encode('utf-8')).hexdigest()
                    print(f"Password calculated for timestamp {ts} in line {n} is {pw}")
                    wl.write(pw.strip() + '\n')
                n = n+1
finally:
    print("Terminou!")