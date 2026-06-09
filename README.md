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

## Gerar executável (Windows / Linux / macOS)

Você precisa gerar o executável **no próprio sistema operacional** (não é “cross-compile” na prática).

1) Instale o PyInstaller:

```bash
python -m pip install -U pyinstaller
```

2) Gere o executável:

```bash
python build.py
```

Saída:
- Windows: `dist/PinterestDownloader.exe`
- Linux/macOS: `dist/PinterestDownloader`

## Observações importantes

- Se o board for privado, o Pinterest pode exigir login. O `gallery-dl` suporta autenticação via cookies (veja a documentação do `gallery-dl`).
- O Pinterest muda com frequência; se parar de funcionar, normalmente é o `gallery-dl` que precisa ser atualizado:

```bash
python -m pip install -U gallery-dl
```
