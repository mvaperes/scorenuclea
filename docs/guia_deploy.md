# Guia de Deploy — Dashboard ScoreNÚCLEA

Passo-a-passo para colocar o dashboard no ar antes da entrega final.

## Opção 1 — Render (recomendado, free tier)

### 1. Pré-requisito: GitHub público

1. Criar conta em [github.com](https://github.com) (se não tiver)
2. Criar repositório **público** chamado `scorenuclea`
3. No terminal (dentro da pasta do projeto):
   ```bash
   git init
   git add .
   git commit -m "ScoreNUCLEA - entrega Sprint 4 DataSquad"
   git branch -M main
   git remote add origin https://github.com/<seu-usuario>/scorenuclea.git
   git push -u origin main
   ```

### 2. Deploy no Render

1. Acessar [render.com](https://render.com) → criar conta com GitHub
2. **New +** → **Web Service**
3. Conectar o repositório `scorenuclea`
4. Configurar:
   - **Name:** `scorenuclea-datasquad`
   - **Region:** Oregon (free)
   - **Branch:** main
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt && python src/train_model.py`
   - **Start Command:** *(deixar vazio — usa o Procfile)*
   - **Plan:** Free
5. Clicar em **Create Web Service**
6. Aguardar 5–8 minutos. A URL pública aparece no topo (algo como `https://scorenuclea-datasquad.onrender.com`)

### 3. Limitações do free tier (importante para a banca)

- O serviço **hiberna após 15 min de inatividade**. O primeiro acesso após hibernação demora ~30s para acordar.
- **Antes da apresentação à banca:** acessar a URL 1 minuto antes para aquecer.

---

## Opção 2 — Oracle Cloud (sua OCI em mvperes.com.br)

Se quiser usar sua infraestrutura existente com Cloudflare Tunnel:

```bash
# Na VM Oracle:
cd ~ && git clone https://github.com/<seu-usuario>/scorenuclea.git
cd scorenuclea
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/train_model.py

# Criar serviço systemd
sudo tee /etc/systemd/system/scorenuclea.service > /dev/null <<EOF
[Unit]
Description=ScoreNUCLEA Dashboard
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/scorenuclea
Environment="PORT=8050"
ExecStart=/home/ubuntu/scorenuclea/.venv/bin/gunicorn --chdir src app:server --bind 0.0.0.0:8050 --timeout 120
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now scorenuclea
```

Depois adicionar regra no Cloudflare Tunnel para `scorenuclea.mvperes.com.br → http://localhost:8050`.

**Vantagem:** sem hibernação, domínio bonito.
**Custo:** zero (você já tem a VM).

---

## Opção 3 — Hugging Face Spaces

Mais simples, mas menos "profissional" pra banca financeira:

1. Criar conta em [huggingface.co](https://huggingface.co)
2. **New Space** → SDK: **Docker** (ou Gradio com adaptação)
3. Apontar pro repo GitHub
4. URL: `https://huggingface.co/spaces/<seu-usuario>/scorenuclea`

---

## Verificação final antes da entrega

- [ ] URL pública abre em janela anônima sem erro
- [ ] Filtros respondem
- [ ] Gráficos renderizam
- [ ] Atualizei o link no PPT (slides 7, 13, 14)
- [ ] Atualizei o link no README do GitHub
- [ ] Atualizei o link na descrição do vídeo YouTube
