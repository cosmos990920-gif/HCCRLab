# Render 部署使用说明

本文档介绍如何使用 `scripts/render_deploy.sh` 在 Render 上部署项目（后端与前端均通过 Docker 部署）。

## 1. 先决条件

1. **Render CLI**  
   - 安装：参考 [Render CLI 文档](https://render.com/docs/cli)。  
   - 登录：执行 `render login` 或配置 `RENDER_API_KEY`。
2. **Docker**：用于本地镜像校验（可通过 `--skip-docker-test` 跳过）。  
3. **Python 3**：运行 `backend/check_render_ready.py`（可通过 `--skip-precheck` 跳过）。  
4. **项目代码完整**：确保 `render.yaml`、`backend/Dockerfile`、`frontend/Dockerfile` 等关键文件存在。

## 2. 脚本概览

```text
scripts/render_deploy.sh
├─ Render 配置自检（backend/check_render_ready.py）
├─ Docker 构建冒烟测试（backend & frontend）
└─ 调用 Render CLI Blueprint (deploy / launch / diff)
```

默认行为：`deploy` → 直接根据 `render.yaml` 更新 Render 上的服务。

## 3. 常用命令

| 场景 | 命令 |
| --- | --- |
| 查看帮助 | `./scripts/render_deploy.sh --help` |
| 仅查看将要执行的步骤（不实际执行） | `./scripts/render_deploy.sh --dry-run` |
| 标准部署（推荐） | `./scripts/render_deploy.sh` |
| 启动一套新的环境 | `./scripts/render_deploy.sh --launch` |
| 查看 blueprint 与线上差异 | `./scripts/render_deploy.sh --diff` |
| 指定 blueprint（非默认路径） | `./scripts/render_deploy.sh --blueprint ./deployments/alt.yaml` |
| 跳过自检或 Docker 构建 | `./scripts/render_deploy.sh --skip-precheck --skip-docker-test` |

> Windows PowerShell 下建议使用 `bash ./scripts/render_deploy.sh` 或 WSL。

## 4. 环境变量

| 变量 | 说明 | 默认值 |
| --- | --- | --- |
| `BLUEPRINT_PATH` | `render.yaml` 的路径 | 项目根目录下 `render.yaml` |
| `RENDER_CLI_BIN` | Render CLI 可执行文件名 | `render` |
| `PYTHON_BIN` | 用于运行自检脚本的 Python | `python3`（自动回退到 `python`） |
| `SKIP_PRECHECK` | 设为 `true` 可跳过自检 | `false` |
| `SKIP_DOCKER_TEST` | 设为 `true` 可跳过本地 Docker 构建 | `false` |

示例：

```bash
BLUEPRINT_PATH=./deploy/render.cn.yaml \
SKIP_DOCKER_TEST=true \
./scripts/render_deploy.sh deploy
```

## 5. 数据库创建与数据同步

### 5.1 初始化数据库

- `render.yaml` 中已经包含 `databases.robot-warehouse-db` 定义。  
  - 第一次执行 `./scripts/render_deploy.sh --launch`（或在 Render 控制台中 “Apply Blueprint”）会自动创建 PostgreSQL 实例，并生成连接信息。  
- 如果需要手动创建：  
  1. 登录 [Render Dashboard](https://dashboard.render.com/)  
  2. New → PostgreSQL → 填写名称（如 `robot-warehouse-db`）  
  3. 选择区域、实例类型，点击 Create Database  
  4. 在数据库详情页复制 `HOST / PORT / USER / PASSWORD / DATABASE`，用于应用的环境变量或数据同步。

### 5.2 同步现有数据（可选）

如果需要把已有环境的数据同步到 Render：

1. **从源数据库导出**
   ```bash
   pg_dump -Fc \
     -h <source_host> -p <source_port> \
     -U <source_user> <source_db> \
     > robot_warehouse.dump
   ```
2. **导入到 Render 数据库**  
   - 在 Render Dashboard 的数据库页面，点击 “Connect” 获取连接字符串。  
   - 在本地导入：
     ```bash
     export PGHOST=<render_host>
     export PGPORT=<render_port>
     export PGUSER=<render_user>
     export PGPASSWORD=<render_password>
     export PGDATABASE=robot_warehouse

     pg_restore --clean --no-owner --no-privileges \
       -d "$PGDATABASE" robot_warehouse.dump
     ```
   - 小型数据也可以使用 `psql < backup.sql`。
3. **重新运行初始化脚本**（如需）  
   - `./scripts/render_deploy.sh --skip-docker-test` 会触发 `migrate / collectstatic / createcachetable / create_test_user`。  
   - 或在 Render 服务中执行 `python manage.py migrate --noinput` 等命令，确认 schema 最新。

> 提示：Render 数据库启用了 TLS，若使用 `psql`/`pg_restore` 报证书错误，可在连接字符串中添加 `sslmode=require`，或下载 Render 提供的证书。

### 5.3 定期同步策略

- **一次性导入**：满足在 Render 上搭建独立环境的需求。  
- **双向同步**：建议结合 `pg_dump` + `pg_restore` 或使用逻辑复制（Render 支持自带的 PostgreSQL 复制，但需自行搭建）。  
- **只读快照**：可使用 Render Dashboard 的 “Manual Snapshot” 功能备份，再通过下载链接恢复到本地测试环境。

## 6. 推荐部署流程

1. **更新代码并通过 CI / 本地测试**  
2. **运行脚本**  
   ```bash
   ./scripts/render_deploy.sh
   ```
3. **监控输出**  
   - 自检通过后会进入 Docker 构建阶段。  
   - Render CLI 输出显示 blueprint 执行过程。  
4. **Render 控制台验证**  
   - 打开 Render 服务页面，确认最新部署状态为 `Live`。  
   - 访问前端/后端 URL 做一次冒烟测试。

## 7. 故障排查

| 问题 | 可能原因 | 解决建议 |
| --- | --- | --- |
| `render: command not found` | 未安装或未配置 Render CLI | 重新安装 CLI 并执行 `render login` |
| 自检失败 | 缺少必需文件/配置 | 根据终端提示补齐 `requirements-render.txt`、`settings_render.py` 等 |
| Docker 构建失败 | Dockerfile 语法错误 / 依赖缺失 | 本地 `docker build` 调试，修复后再运行脚本 |
| Blueprint 执行失败 | Render CLI 未授权 / YAML 配置错误 | 检查 Render CLI 登录状态、`render.yaml` 语法 |
| Windows 无法执行脚本 | 没有 bash 环境 | 使用 Git Bash / WSL / 在 CI 中运行 |

## 8. 常见问题

- **只想更新 Render 对象，不想跑 Docker 构建**  
  使用 `--skip-docker-test`。
- **只想做配置 diff**  
  `./scripts/render_deploy.sh --diff`。
- **多套 blueprint**  
  使用 `--blueprint` 或设置 `BLUEPRINT_PATH`。

## 9. 参考资料

- `render.yaml`：Render Blueprint 的核心定义  
- `backend/check_render_ready.py`：自检脚本逻辑  
- Render 官方文档：<https://render.com/docs>

如需进一步自动化，可在 CI 中调用该脚本，结合 Render API Key 实现无人值守部署。


