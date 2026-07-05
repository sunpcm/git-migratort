# Architecture Design

## 目标

Git Repository Migration Toolkit 面向企业 Git 平台迁移。第一阶段支持 GitLab CE/EE 到 Forgejo，后续扩展 GitHub、Gitea 时不改核心迁移流程，只新增 Provider。

核心约束：

- 平台访问全部走 REST API
- 仓库数据迁移全部走 `git clone --mirror` 和 `git push --mirror`
- 不依赖 GitLab SDK、Forgejo SDK
- 支持 Dry Run，正式执行前可生成迁移计划
- 默认幂等，已存在组织或仓库不视为失败

## 分层

```text
CLI
 |
 |-- Config
 |-- Models
 |-- Providers
 |     |-- SourceProvider
 |     |-- TargetProvider
 |
 |-- Services
       |-- Exporter
       |-- Planner
       |-- Creator
       |-- MirrorService
       |-- Verifier
       |-- Migrator
```

## Provider 边界

`SourceProvider` 负责源平台读取：

- group/project inventory
- branch 列表
- tag 列表
- default branch HEAD

`TargetProvider` 负责目标平台操作：

- organization 是否存在
- 创建 organization
- repository 是否存在
- 创建 repository
- 生成目标 clone URL
- branch/tag/HEAD 查询

Service 层不直接调用 GitLab 或 Forgejo 的 API 路径。新增 GitHub 或 Gitea 时，应新增 Provider，并复用现有 Service。

## 核心流程

### export

```text
GitLabProvider
  -> list_groups()
  -> list_projects()
Exporter
  -> Inventory
  -> inventory.json
```

分页逻辑在 Provider 内部处理，避免 Service 层理解具体平台分页方式。

### plan / dry-run

```text
Inventory + TargetProvider + MigrationConfig
  -> Planner
  -> MigrationPlan
```

`MigrationPlan` 是企业迁移的核心中间层。Dry Run 只构建和展示 plan，不执行 create、push 或远端修改。

### create

```text
MigrationPlan
  -> Creator
  -> Forgejo organization/repository
```

Creator 必须幂等。目标已存在时跳过，不抛业务异常。

### mirror

```text
MigrationPlan.repositories_to_migrate
  -> git clone --mirror
  -> git push --mirror
  -> cleanup temp dir
```

MirrorService 支持多线程、失败重试和最终清理。每个仓库使用独立临时目录，避免并发冲突。

### verify

```text
SourceProvider + TargetProvider
  -> branches/tags/default HEAD
  -> Markdown report
```

第一阶段验证 branch 数量、tag 数量、default branch HEAD。后续可以扩展为 ref-level diff、protected branch、LFS、release、issue 等迁移校验。

## Dry Run 语义

`--dry-run` 必须保证：

- 不创建 organization
- 不创建 repository
- 不执行 `git clone`
- 不执行 `git push`
- 不删除或覆盖远端仓库

允许执行：

- 读取源平台 inventory
- 查询目标平台现状
- 输出计划

## 默认安全策略

```yaml
migration:
  skip_archived: true
  overwrite_existing: false
```

含义：

- 归档仓库默认跳过
- 目标仓库已存在默认跳过
- 覆盖迁移必须显式配置

## 扩展 Provider

新增平台时，实现以下接口：

```python
class GitHubProvider(SourceProvider, TargetProvider):
    ...
```

新增 Provider 后，CLI 可以进一步扩展为：

```bash
git-migrator migrate --source gitlab --target github
git-migrator migrate --source gitea --target forgejo
```

当前第一阶段 CLI 固定 GitLab -> Forgejo，是为了先收敛业务闭环。

## 风险与后续增强

第一阶段尚未迁移：

- Issues
- Merge Requests / Pull Requests
- Wikis
- Releases
- LFS 对象
- Protected branches
- Webhooks
- CI/CD variables

这些内容不应混入仓库 mirror 流程。长期建议为每类资源单独建 service 和 verification report，避免一个命令同时承担过多不可回滚的副作用。

