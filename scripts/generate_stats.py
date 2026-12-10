import os, json, base64
from pathlib import Path
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
USER = os.environ.get('GITHUB_REPOSITORY_OWNER', 'cristvoxel')

def api(path):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-stats'}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urlopen(Request('https://api.github.com' + path, headers=headers), timeout=30) as response:
        return json.load(response)

def render(name, title, rows):
    frame = base64.b64encode((ASSETS / 'stats-frame.png').read_bytes()).decode()
    content = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="670" height="425" viewBox="0 0 670 425"><style>text{{font-family:Verdana,sans-serif;fill:#52634b}} @media(prefers-color-scheme:dark){{text{{fill:#e0e8ce}}}}</style><image width="670" height="425" xlink:href="data:image/png;base64,{frame}"/><text x="335" y="140" text-anchor="middle" font-size="27" font-weight="bold">{escape(title)}</text>'
    for i,(label,value) in enumerate(rows):
        y=185+i*40
        content += f'<text x="115" y="{y}" font-size="22">{escape(str(label))}</text><text x="555" y="{y}" text-anchor="end" font-size="22">{escape(str(value))}</text>'
    (ASSETS / name).write_text(content+'</svg>',encoding='utf-8')

def main():
    user=api(f'/users/{USER}')
    repos=[]
    for page in range(1,1000):
        batch=api(f'/users/{USER}/repos?per_page=100&page={page}&type=owner')
        repos.extend(batch)
        if len(batch)<100: break
    repos=[r for r in repos if not r['private']]
    render('stats.svg','Estadísticas',[('Repositorios',user['public_repos']),('Estrellas',sum(r['stargazers_count'] for r in repos)),('Seguidores',user['followers']),('Siguiendo',user['following'])])
    langs={}
    for repo in repos:
        if repo['fork']: continue
        for lang,n in api(f"/repos/{repo['full_name']}/languages").items():
            langs[lang]=langs.get(lang,0)+n
    total=sum(langs.values())
    rows=[(k,f'{v/total:.1%}') for k,v in sorted(langs.items(),key=lambda x:-x[1])[:4]] if total else [('Sin datos','—')]
    render('languages.svg','Lenguajes',rows)

if __name__=='__main__': main()
