# Pradya 系统调试文档

## 概述
本文档提供 Pradya 系统的常见问题诊断和解决方案。

## 快速诊断

### 系统状态检查
```bash
# 检查 Docker 容器状态
docker ps -a

# 查看应用日志
tail -f logs/pradya.log

# 检查数据库连接
curl http://localhost:8000/api/v1/health/detailed
```

## 常见问题及解决方案

### 1. 数据库连接问题

#### 问题：PostgreSQL 连接失败
**错误信息**: `Failed to connect to PostgreSQL: role "pradya_user" does not exist`

**原因分析**:
- 应用连接到本地 PostgreSQL 而非 Docker 容器
- 环境变量配置错误
- Docker 容器未启动

**解决步骤**:
```bash
# 1. 确认 Docker 容器运行
docker ps | grep pradya_postgres

# 2. 测试容器内数据库连接
docker exec pradya_postgres psql -U pradya_user -d pradya -c "\du"

# 3. 检查本地 PostgreSQL 服务
brew services list | grep postgresql

# 4. 停止本地 PostgreSQL（如果在运行）
brew services stop postgresql@15

# 5. 重启应用
./start.sh
```

#### 问题：Neo4j 连接失败
**错误信息**: `Failed to establish connection to Neo4j`

**解决方案**:
```bash
# 检查 Neo4j 容器状态
docker logs pradya_neo4j

# 访问 Neo4j 浏览器
open http://localhost:7474
# 凭据: neo4j/pradya_password

# 重置 Neo4j 容器
docker-compose restart neo4j
```

#### 问题：Redis 连接失败
**解决方案**:
```bash
# 测试 Redis 连接
docker exec pradya_redis redis-cli -a pradya_password ping

# 查看 Redis 日志
docker logs pradya_redis
```

### 2. 应用启动问题

#### 问题：端口被占用
**错误信息**: `Address already in use`

**解决方案**:
```bash
# 查找占用端口的进程
lsof -i :8000

# 杀死进程（替换 PID）
kill -9 <PID>

# 或使用脚本停止所有相关进程
pkill -f uvicorn
```

#### 问题：Python 依赖缺失
**解决方案**:
```bash
# 激活虚拟环境
source .venv/bin/activate

# 重新安装依赖
pip install -r requirements.txt

# 检查依赖版本
pip list
```

### 3. API 调试

#### 健康检查端点
```bash
# 基础健康检查
curl http://localhost:8000/api/v1/health/

# 详细健康检查（包含数据库状态）
curl http://localhost:8000/api/v1/health/detailed

# API 文档
open http://localhost:8000/api/v1/docs
```

#### 实体管理测试
```bash
# 获取所有实体
curl http://localhost:8000/api/v1/entities/

# 创建测试实体
curl -X POST http://localhost:8000/api/v1/entities/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试产品",
    "type": "Product",
    "properties": {"brand": "测试品牌", "price": 100}
  }'
```

#### 图谱查询测试
```bash
# 查询节点
curl http://localhost:8000/api/v1/graph/nodes?limit=10

# 查询关系
curl http://localhost:8000/api/v1/graph/relationships?limit=10
```

### 4. 数据库调试

#### PostgreSQL 操作
```bash
# 连接到 PostgreSQL
docker exec -it pradya_postgres psql -U pradya_user -d pradya

# 常用 SQL 查询
\dt                           # 列出所有表
SELECT * FROM entities LIMIT 5;
SELECT * FROM task_executions ORDER BY created_at DESC LIMIT 10;
```

#### Neo4j 操作
```bash
# 通过浏览器访问: http://localhost:7474
# 或使用 Cypher Shell
docker exec -it pradya_neo4j cypher-shell -u neo4j -p pradya_password

# 常用 Cypher 查询
MATCH (n) RETURN n LIMIT 10;
MATCH (n)-[r]->(m) RETURN n, r, m LIMIT 10;
CALL db.schema.visualization();
```

#### Redis 操作
```bash
# 连接到 Redis
docker exec -it pradya_redis redis-cli -a pradya_password

# 常用命令
INFO
KEYS *
GET some_key
```

## 日志分析

### 日志位置
- 应用日志: `logs/pradya.log`
- Docker 容器日志: `docker logs <container_name>`

### 日志级别配置
在 `.env` 文件中设置:
```bash
LOG_LEVEL=DEBUG  # 增加详细日志输出
DEBUG=True       # 启用调试模式
```

### 关键日志模式
```bash
# 搜索错误
grep -i error logs/pradya.log

# 搜索数据库连接
grep -i "connection" logs/pradya.log

# 搜索特定时间范围
grep "2025-08-13T10:" logs/pradya.log
```

## 性能调试

### 数据库查询性能
```bash
# PostgreSQL 查询分析
docker exec pradya_postgres psql -U pradya_user -d pradya -c "
  SELECT query, calls, total_time, mean_time 
  FROM pg_stat_statements 
  ORDER BY total_time DESC LIMIT 10;"

# Neo4j 查询分析
# 在 Neo4j 浏览器中使用 PROFILE 或 EXPLAIN
PROFILE MATCH (n)-[r]->(m) RETURN count(*)
```

### 应用性能监控
```bash
# 检查内存使用
docker stats pradya_app pradya_postgres pradya_neo4j pradya_redis

# 检查进程状态
ps aux | grep uvicorn
```

## 开发环境重置

### 完全重置
```bash
# 停止所有容器
docker-compose down

# 删除所有数据卷（注意：会丢失数据）
docker volume prune -f

# 重新构建并启动
docker-compose up -d --build

# 等待服务启动
sleep 30

# 验证所有服务
curl http://localhost:8000/api/v1/health/detailed
```

### 部分重置
```bash
# 只重启应用
docker-compose restart app

# 重置数据库（保留容器）
docker exec pradya_postgres psql -U pradya_user -d pradya -c "
  DROP SCHEMA public CASCADE;
  CREATE SCHEMA public;
  GRANT ALL ON SCHEMA public TO pradya_user;"

# 重新初始化
./start.sh
```

## 故障排除清单

### 启动前检查
- [ ] Docker Desktop 已启动
- [ ] 端口 8000, 5432, 7474, 7687, 6379 未被占用
- [ ] `.env` 文件存在且配置正确
- [ ] 虚拟环境已创建 (`.venv/`)

### 启动时检查
- [ ] 所有 Docker 容器状态为 `healthy`
- [ ] 无错误日志输出
- [ ] 健康检查端点正常响应
- [ ] API 文档可以访问

### 运行时监控
- [ ] 日志无异常错误
- [ ] API 响应时间正常
- [ ] 数据库连接稳定
- [ ] 内存使用在合理范围

## 联系支持

如果问题仍然存在，请收集以下信息：

```bash
# 系统信息
uname -a
docker version
python --version

# 容器状态
docker ps -a
docker-compose logs

# 应用日志
tail -100 logs/pradya.log

# 网络状态
netstat -tulpn | grep -E '(5432|7474|7687|6379|8000)'
```

将以上信息一并提供给技术支持团队。