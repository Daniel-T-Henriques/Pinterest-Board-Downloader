# Pinterest Folder (Board) Image Downloader

Aplicativo simples (GUI) para colar um link de pasta/board do Pinterest e baixar todas as imagens para uma pasta no seu computador.

## Requisitos (para rodar via Python)

- Windows / Linux / macOS
- Python 3.10+ instalado
- O `gallery-dl` (o app instala automaticamente se faltar, ou você pode instalar manualmente)

## Como usar

1) (Opcional) Crie e ative um virtualenv.

2) Instale dependências:

```bash
python -m pip install -U pip
python -m pip install -r requirements.txt
```

3) Rode o app:

```bash
python app.py
```

4) Cole o link do Pinterest (ex.: um board) e escolha a pasta de destino.

## Como exportar para PC (Windows) e Mac (macOS)

### Opção 1: Compilação automática na nuvem (GitHub Actions) — Recomendado
O repositório já possui um workflow configurado para compilar automaticamente tanto a versão Windows (`.exe`) quanto a versão Mac (`.zip` com `.app`):

1. Envie suas alterações para o GitHub (`git push`).
2. Acesse a aba **Actions** no seu repositório no GitHub.
3. Selecione o workflow **Build Executables (PC & Mac)** e clique em **Run workflow**.
4. Ao finalizar, baixe os arquivos prontos na seção **Artifacts**:
   - `PinterestDownloader-Windows`: executável `.exe` pronto para Windows.
   - `PinterestDownloader-macOS`: pacote `.zip` contendo o app para Mac.

---

### Opção 2: Compilação local

#### No Windows (PC):
1. Instale o PyInstaller:
   ```bash
   python -m pip install -U pyinstaller
   ```
2. Execute o script de build:
   ```bash
   python build.py
   ```
3. O executável autônomo será gerado em:
   - `dist/PinterestDownloader.exe`

#### No Mac (macOS):
1. No terminal do Mac, instale dependências e PyInstaller:
   ```bash
   pip3 install -r requirements.txt
   pip3 install -U pyinstaller
   ```
2. Execute:
   ```bash
   python3 build.py
   ```
3. A aplicação e o arquivo compactado serão gerados em:
   - `dist/PinterestDownloader.app`
   - `dist/PinterestDownloader-macOS.zip`

> [!NOTE]
> No macOS, ao abrir pela primeira vez um app não assinado pela Apple Store, pode ser necessário clicar com o botão direito nele e selecionar **Abrir** (ou liberar em *Ajustes do Sistema > Privacidade e Segurança*).

## Observações importantes

- O executável gerado já embute o `gallery-dl` internamente, dispensando a instalação do Python na máquina do usuário final.
- Se o board for privado, o Pinterest pode exigir login. O `gallery-dl` suporta autenticação via cookies (veja a documentação oficial do `gallery-dl`).
- O Pinterest atualiza sua estrutura com frequência. Se downloads falharem no futuro, basta atualizar a dependência do `gallery-dl` e gerar um novo build.

