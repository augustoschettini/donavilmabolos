# Dona Vilma Bolos

Site institucional de confeitaria artesanal em Caieiras, com catálogo e encomendas pelo WhatsApp.

## Visualização local

```powershell
python scripts/serve.py --port 8780
```

Abra [http://127.0.0.1:8780/](http://127.0.0.1:8780/). O preview usa `dist/`, gerado com marcação `noindex`.

## Atualizar o GitHub Pages

O Pages publica a raiz da branch `main` no domínio configurado em `CNAME`. Edite o conteúdo em `scripts/content.py`, o contato e o manifesto de fotos em `scripts/site_config.py`, e o CSS e JavaScript em `src/`. Depois regenere e inclua as páginas e metadados atualizados no PR para `main`.

```powershell
python scripts/build.py --production --origin https://donavilmabolos.com.br --pages-root
```

O comando atualiza `index.html`, as rotas internas, `404.html`, `robots.txt` e `sitemap.xml` na raiz. Os HTML reutilizam os ativos de `src/`. Após a integração, confira o deploy do GitHub Pages e o site no domínio próprio.
