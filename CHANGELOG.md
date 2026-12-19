# Changelog — FILO MAID

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e versionamento semântico com estágio alpha (ver [VERSIONING.md](./VERSIONING.md)).

## [Unreleased]

## [1.1.0-alpha.1] — 2026-12-19

### Added

- Sistema de versionamento centralizado em `filomaid/version.py` (versão
  SemVer, versão PEP 440, rótulo alpha, data de release e nome do produto).
- Endpoint `GET /api/version` e inclusão da versão em `GET /api/health` e nos
  payloads JSON de inferência.
- Exibição dinâmica da versão no cabeçalho da interface web, no launcher
  desktop e nos artefatos de build (`VERSION.txt` e ZIP versionado).
- Política de versionamento em `VERSIONING.md` e este changelog.

### Changed

- Identidade visual do frontend reformulada para tons pastéis de rosa, com
  tipografia e componentes harmonizados.
- Inclusão da ilustração do produto como logo no cabeçalho e criação de
  favicons derivados (`frontend/assets/`).
- Aplicação renomeada de `specmat` para FILO MAID em código, CLI, executável,
  manual, documentação e metadados de build.
- Manual do usuário atualizado para a versão alpha 1.1.

### Fixed

- Formulário não bloqueia mais o envio por causa de campos numéricos ocultos
  com `step` incompatível com o valor default.
- Grupos de opções dinâmicos (`MCMC`/`ML`) respeitam corretamente o atributo
  `hidden`.
- Relações padrão de estados são carregadas automaticamente quando nenhum
  arquivo de metadados é enviado.

## [1.0.0-alpha.1] — 2026-12-14

### Added

- Versão inicial alpha 1.0 da aplicação: representação esparsa por homólogos,
  fusão aglomerativa de triplas, encoder geométrico de estados, modelos
  filogenéticos A (CTMC) e B (BM/OU), busca MCMC + parallel tempering e
  máxima verossimilhança + annealing.
- Interface web com árvore SVG, suporte/consenso, logs da reconstrução e
  time-lapse de 5 segundos.
- Manual do usuário, dados de exemplo, testes automatizados e empacotamento
  Windows via PyInstaller.

[Unreleased]: ./VERSIONING.md
[1.1.0-alpha.1]: ./VERSIONING.md
[1.0.0-alpha.1]: ./VERSIONING.md
