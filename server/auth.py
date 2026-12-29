import re,secrets
from psycopg.types.json import Jsonb
from .db import DB,Row,uid,require,LOCAL
from .messages import mail,mobile

def email_of(value:str) -> str:
    """@helper Normalize a submitted address or reject invalid signup and invitation recipients."""
    address=value.strip().lower()
    require(len(address)<=254 and re.fullmatch(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}",address),"Enter a valid email",422)
    return address

def current(db:DB,token:str) -> Row:
    """@helper Look up an active user by unexpired session cookie. Return an empty mapping when signed out."""
    return db.execute("""select p.email,p.name,p.phone,p.role from people p join sessions s using(email)
       where s.token=%s and s.expires>now() and p.active""",(token,)).fetchone() or {}

def begin(db:DB,f:Row) -> Row:
    """@main Start mobile verification for a login or signup. Save challenge, send codes and return local-only previews."""
    email=email_of(f['email'])
    phone=re.sub(r"[ ()-]","",f["phone"])
    require(re.fullmatch(r"\+[1-9]\d{7,14}",phone),"Include a country code starting with +",422)
    person=db.execute("select *,expires>now() valid from people where email=%s",(email,)).fetchone()
    profile:Row={}
    if f.get("name"):
        invite=f.get("invite","")
        require(not person or (invite and person["invite"]==invite and person["valid"]),"Account exists or invite expired",409)
        require(person or not invite,"Unknown invitation",403)
        profile={"name":f["name"],"phone":phone,"invite":invite,"check":str(secrets.randbelow(900000)+100000)}
    else:
        require(person and person["active"] and person["phone"]==phone,"Check details or ask for account approval")
    recent=db.execute("select count(*) n from challenges where created>now()-interval '10 minutes' and (email=%s or profile->>'phone'=%s)",(email,phone)).fetchone()
    require(recent and recent["n"]<(100 if LOCAL else 5),"Too many attempts. Try later.",429)
    return challenge(db,email,phone,profile)

def challenge(db:DB,email:str,phone:str,profile:Row) -> Row:
    """@helper Store an expiring mobile code and optional separate email check. Return only permitted challenge fields."""
    token=uid()
    code=str(secrets.randbelow(900000)+100000)
    db.execute("insert into challenges(id,email,code,profile) values(%s,%s,%s,%s)",(token,email,code,Jsonb(profile)))
    if profile:
        mail(email,"Verify your Tarnfield email","Your verification code is "+profile['check'])
    mobile(phone,"Your Tarnfield code is "+code)
    return {"challenge":token,"signup":bool(profile),"code":code if LOCAL else "",
            "check":profile.get('check','') if LOCAL else ""}
