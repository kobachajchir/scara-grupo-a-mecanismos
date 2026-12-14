import json,socket,sys
from pathlib import Path
root=Path(__file__).resolve().parent
s=socket.create_connection(('localhost',9876),timeout=10);s.settimeout(300)
code=(root/sys.argv[1]).read_text(encoding='utf-8-sig') if len(sys.argv)>1 else "print(bpy.context.scene.name)"
s.sendall(json.dumps({'type':'execute_code','params':{'code':code}}).encode());buf=b''
while True:
 b=s.recv(65536)
 if not b:break
 buf+=b
 try:r=json.loads(buf);break
 except json.JSONDecodeError:pass
print(json.dumps(r,ensure_ascii=False));s.close()
