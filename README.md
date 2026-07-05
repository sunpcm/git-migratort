# Git Repository Migration Toolkit

企业 Git 平台迁移工具，第一阶段支持从 GitLab CE/EE 迁移到 Forgejo。工具只使用 REST API 和 `git` CLI，不依赖 GitLab 或 Forgejo SDK。

## 能力范围

- `export`：从 GitLab 导出 Group、Subgroup、Project 到 `inventory.json`
- `create`：根据 inventory 在 Forgejo 创建 Organization 和 Repository，已存在则跳过
- `mirror`：执行 `git clone --mirror` 和 `git push --mirror`
- `verify`：比较源端和目标端 branch、tag、HEAD 信息并生成 Markdown 报告
- `migrate`：串联 `export -> create -> mirror -> verify`
- `migrate --dry-run`：只生成迁移计划，不创建、不 push、不修改目标平台

## 安装

```bash
uv sync --extra dev
```

或使用 pip：

```bash
python -m pip install -e ".[dev]"
```

## 配置

复制示例配置：

```bash
cp config.example.yaml config.yaml
```

建议用环境变量保存 token：

```bash
export GITLAB_TOKEN="glpat-xxx"
export FORGEJO_TOKEN="xxx"
```

`config.yaml`：

```yaml
gitlab:
  url: https://gitlab.example.com
  token: ${GITLAB_TOKEN}
  per_page: 100

forgejo:
  url: https://forgejo.example.com
  token: ${FORGEJO_TOKEN}

mapping:
  AI: AI
  backend: Backend

git:
  transport: ssh

migration:
  workers: 4
  retry_count: 3
  retry_delay_seconds: 5
  skip_archived: true
  overwrite_existing: false
  temp_dir: .migration-tmp
```

## 使用

导出 inventory：

```bash
git-migrator export --config config.yaml --output inventory.json
```

Dry Run：

```bash
git-migrator migrate --config config.yaml --dry-run
```

创建 Forgejo 组织和仓库：

```bash
git-migrator create --config config.yaml --inventory inventory.json
```

镜像迁移：

```bash
git-migrator mirror --config config.yaml --inventory inventory.json --workers 8
```

验证：

```bash
git-migrator verify --config config.yaml --inventory inventory.json --output verification-report.md
```

一键执行：

```bash
git-migrator migrate --config config.yaml --workers 8
```

## 架构

```text
CLI
 |
 |-- Config
 |-- Services
 |     |-- Exporter
 |     |-- Planner
 |     |-- Creator
 |     |-- MirrorService
 |     |-- Verifier
 |     |-- Migrator
 |
 |-- Providers
       |-- BaseProvider
       |-- GitLabProvider
       |-- ForgejoProvider
```

业务流程依赖抽象 Provider，不直接依赖 GitLab / Forgejo 细节。后续新增 GitHub、Gitea 时，实现对应 Provider 即可。

## 安全策略

默认配置：

- `skip_archived: true`：归档仓库默认跳过
- `overwrite_existing: false`：目标仓库已存在默认不覆盖
- `dry-run` 不执行任何创建、push 或删除远端数据动作

`mirror` 会在每个仓库迁移完成后删除本地临时 mirror 目录，不长期保存仓库副本。

## 日志

每次命令运行会创建：

```text
logs/yyyyMMdd-HHmmss.log
```

日志会对 token 和 URL 中的密码片段做脱敏。

## 测试

```bash
uv run pytest
```

单元测试不会访问真实 GitLab、Forgejo，也不会真实执行 clone/push。

