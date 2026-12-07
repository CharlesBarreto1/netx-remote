# NetX Remote

Build personalizado do [RustDesk](https://github.com/rustdesk/rustdesk) 1.5.4 (AGPL-3.0),
apontado para o servidor `rust.netx.dev.br`.

Tudo o que difere do RustDesk original está nesta pasta e em
`.github/workflows/netx-windows.yml`:

- `customize.py`: aplicado no build, depois do checkout. Troca o servidor e a
  chave pública, o nome do aplicativo, os metadados do executável, os ícones e
  as configurações embutidas. Cada troca é conferida; se o código de origem
  mudar e uma troca não casar, o build falha em vez de sair pela metade.
- `icon.svg`: ícone da marca. O workflow gera dele os PNG e ICO.

Gerar: `gh workflow run netx-windows.yml --ref netx-1.5.4`. O resultado sai
como release `netx-remote-1.5.4` (pré-release) e como artifact da execução.

O executável não tem assinatura de código.
