#!/bin/bash
# =====================================================
# FastAPI单词学习项目 - 数据库设置脚本 (Linux/macOS)
# =====================================================
# 此脚本用于在Linux/macOS环境下设置所有数据库
# 确保PostgreSQL已安装并且psql命令可用
# =====================================================

echo "FastAPI单词学习项目 - 数据库设置"
echo "====================================="

# 检查PostgreSQL是否安装
if ! command -v psql &> /dev/null; then
    echo "错误: 未找到PostgreSQL或psql命令不可用"
    echo "请确保PostgreSQL已正确安装"
    exit 1
fi

echo "PostgreSQL已找到，开始设置数据库..."
echo

# 设置数据库连接参数
export PGHOST=localhost
export PGPORT=5432
export PGUSER=postgres

echo "请输入PostgreSQL超级用户(postgres)的密码:"
read -s PGPASSWORD
export PGPASSWORD

echo
echo "1. 设置开发环境数据库..."
psql -h $PGHOST -p $PGPORT -U $PGUSER -f setup_development_db.sql
if [ $? -ne 0 ]; then
    echo "开发环境数据库设置失败"
    exit 1
fi
echo "开发环境数据库设置完成！"

echo
echo "2. 设置测试环境数据库..."
psql -h $PGHOST -p $PGPORT -U $PGUSER -f setup_testing_db.sql
if [ $? -ne 0 ]; then
    echo "测试环境数据库设置失败"
    exit 1
fi
echo "测试环境数据库设置完成！"

echo
echo "3. 设置生产环境数据库..."
echo "注意: 请在生产环境中修改默认密码！"
psql -h $PGHOST -p $PGPORT -U $PGUSER -f setup_production_db.sql
if [ $? -ne 0 ]; then
    echo "生产环境数据库设置失败"
    exit 1
fi
echo "生产环境数据库设置完成！"

echo
echo "====================================="
echo "所有数据库设置完成！"
echo
echo "数据库连接信息:"
echo "开发环境: postgres@localhost:5432/postgres"
echo "测试环境: test_user@localhost:5432/test_db"
echo "生产环境: prod_user@localhost:5432/fastapi_prod"
echo
echo "请更新相应的.env文件中的数据库配置"
echo "====================================="