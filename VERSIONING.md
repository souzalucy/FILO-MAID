# Versionamento — FILO MAID

## Esquema

A aplicação usa **versionamento semântico em estágio alpha**:

```text
MAJOR.MINOR.PATCH-alpha.N
```

Exemplos:

| Versão | Rótulo de release | Significado |
|---|---|---|
| `1.0.0-alpha.1` | alpha 1.0 | versão inicial alpha 1.0 |
| `1.1.0-alpha.1` | alpha 1.1 | mudança de frontend/identidade visual e sistema de versionamento |

A versão canônica para Python/PyPI é a forma PEP 440 equivalente
(`1.1.0a1` para `1.1.0-alpha.1`).

## Regras de incremento

- **MAJOR**: mudanças incompatíveis em CLI, API HTTP, formato de JSON/CSV ou
  formato de arquivos de entrada.
- **MINOR**: novas funcionalidades ou mudanças visíveis de comportamento,
  **incluindo mudanças de frontend, tema visual e identidade do produto**.
- **PATCH**: correções de bug e ajustes internos sem mudança de comportamento
  visível.
- **`alpha.N`**: iterações dentro da mesma linha de versão enquanto o
  produto está em alpha; cada release pública recebe um delta `N` próprio.

Como esta versão está em alpha, `1.1.0-alpha.1` sucede `1.0.0-alpha.1` por
conter mudanças visíveis de frontend e a introdução do sistema de
versionamento.

## Fonte única

O arquivo [filomaid/version.py](./filomaid/version.py) é a fonte única:

- `VERSION`: versão canônica legível (`1.1.0-alpha.1`);
- `VERSION_PEP440`: versão normalizada (`1.1.0a1`), sincronizada com
  `pyproject.toml`;
- `RELEASE_LABEL`: rótulo humano (`alpha 1.1`);
- `RELEASE_DATE`: data ISO da release;
- `APP_NAME`: nome do produto (`FILO MAID`).

A versão é exposta em:

- `GET /api/version` (nome, versão, PEP 440, rótulo e data);
- `GET /api/health`;
- payloads JSON de inferência;
- cabeçalho do frontend e janela do launcher;
- `VERSION.txt` dentro do pacote Windows;
- nomes dos artefatos versionados de build.

## Processo de release

1. Atualizar `filomaid/version.py` (`VERSION`, `VERSION_PEP440`,
   `RELEASE_LABEL`, `RELEASE_DATE`).
2. Atualizar a versão em `pyproject.toml` para o valor PEP 440 equivalente.
3. Registrar a mudança em `CHANGELOG.md`.
4. Atualizar o manual do usuário e os artefatos de documentação quando
   aplicável.
5. Rodar a suíte de testes e validar o frontend (inclusive por navegador
   headless).
6. Reconstruir o executável com o script de build.
7. Criar a tag anotada `v<versão>` no commit da release.
8. Fazer push do commit e da tag.

## Tags Git

As releases são identificadas por tags anotadas `v<versão>`, por exemplo:

```text
v1.0.0-alpha.1
v1.1.0-alpha.1
```

O script de build lê a versão diretamente de `filomaid/version.py`, então não
há versão duplicada no código de empacotamento.
