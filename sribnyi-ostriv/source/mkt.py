# тестова збірка з одноразовим паролем (лише локально)
import hashlib,base64,os,json,subprocess,secrets
def build(out='t-ostriv.html'):
    pw=secrets.token_hex(8);s=os.urandom(16);h=hashlib.pbkdf2_hmac('sha256',pw.encode(),s,600000);b=lambda x:base64.b64encode(x).decode()
    subprocess.run(['python3','build.py'],check=True,cwd='/home/claude/site',env={**os.environ,'OUT':out,'ADMIN_JSON':json.dumps({'salt':b(s),'hash':b(h)})});return pw
