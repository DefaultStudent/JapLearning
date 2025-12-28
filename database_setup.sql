-- =====================================================
-- FastAPI单词学习项目 - 数据库设置脚本 (修复版)
-- =====================================================
-- 此脚本用于创建所有环境的数据库、用户和表结构
-- 支持开发、测试和生产环境
-- 修复了权限设置、数据库创建和编码问题
-- =====================================================

-- =====================================================
-- 1. 开发环境数据库设置
-- =====================================================

-- 连接到postgres数据库执行以下命令
\c postgres;

-- 确保postgres用户存在并设置密码
ALTER USER postgres WITH PASSWORD 'yourpassword';

-- 创建开发环境专用数据库（使用模板数据库的默认排序规则）
DROP DATABASE IF EXISTS word_learning_dev;
CREATE DATABASE word_learning_dev
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

-- =====================================================
-- 2. 测试环境数据库设置
-- =====================================================

-- 创建测试环境数据库
DROP DATABASE IF EXISTS word_learning_test;
CREATE DATABASE word_learning_test
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

-- 创建测试用户
DROP USER IF EXISTS test_user;
CREATE USER test_user WITH
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    INHERIT
    NOREPLICATION
    CONNECTION LIMIT -1
    PASSWORD 'test_password';

-- 授予测试用户对测试数据库的权限
GRANT CONNECT ON DATABASE word_learning_test TO test_user;
GRANT USAGE ON SCHEMA public TO test_user;
GRANT CREATE ON SCHEMA public TO test_user;
GRANT ALL PRIVILEGES ON DATABASE word_learning_test TO test_user;

-- =====================================================
-- 3. 生产环境数据库设置
-- =====================================================

-- 创建生产环境数据库
DROP DATABASE IF EXISTS word_learning_prod;
CREATE DATABASE word_learning_prod
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

-- 创建生产用户
DROP USER IF EXISTS prod_user;
CREATE USER prod_user WITH
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    INHERIT
    NOREPLICATION
    CONNECTION LIMIT -1
    PASSWORD 'your_secure_production_password';

-- 授予生产用户对生产数据库的权限
GRANT CONNECT ON DATABASE word_learning_prod TO prod_user;
GRANT USAGE ON SCHEMA public TO prod_user;
GRANT CREATE ON SCHEMA public TO prod_user;
GRANT ALL PRIVILEGES ON DATABASE word_learning_prod TO prod_user;

-- =====================================================
-- 4. 表结构创建脚本
-- =====================================================
-- 注意：以下脚本需要在各自的数据库中执行

-- =====================================================
-- 4.1 开发环境表结构 (在word_learning_dev数据库中执行)
-- =====================================================

\c word_learning_dev;

-- 创建words表
DROP TABLE IF EXISTS words CASCADE;
CREATE TABLE words (
    id VARCHAR PRIMARY KEY,
    word VARCHAR NOT NULL,
    attr VARCHAR NOT NULL,
    detail VARCHAR NOT NULL,
    insert_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    update_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    study_time TIMESTAMP WITH TIME ZONE NULL,
    learned_time VARCHAR DEFAULT '0' NOT NULL
);

-- 创建索引以优化查询性能
CREATE INDEX idx_words_word ON words(word);
CREATE INDEX idx_words_study_time ON words(study_time);
CREATE INDEX idx_words_learned_time ON words(learned_time);
CREATE INDEX idx_words_insert_time ON words(insert_time);

-- 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_time_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.update_time = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 创建更新时间触发器
DROP TRIGGER IF EXISTS update_words_updated_time ON words;
CREATE TRIGGER update_words_updated_time
    BEFORE UPDATE ON words
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_time_column();

-- 插入开发环境示例数据
INSERT INTO words (id, word, attr, detail) VALUES
('dev1', 'hello', 'n.', '你好，问候语'),
('dev2', 'world', 'n.', '世界，全世界'),
('dev3', 'python', 'n.', 'Python编程语言'),
('dev4', 'database', 'n.', '数据库'),
('dev5', 'api', 'n.', '应用程序编程接口'),
('dev6', 'fastapi', 'n.', '快速API框架'),
('dev7', 'postgresql', 'n.', 'PostgreSQL数据库'),
('dev8', 'docker', 'n.', 'Docker容器技术'),
('dev9', 'rest', 'n.', 'REST架构风格'),
('dev10', 'json', 'n.', 'JSON数据格式');

-- =====================================================
-- 4.2 测试环境表结构 (在word_learning_test数据库中执行)
-- =====================================================

\c word_learning_test;

-- 创建words表
DROP TABLE IF EXISTS words CASCADE;
CREATE TABLE words (
    id VARCHAR PRIMARY KEY,
    word VARCHAR NOT NULL,
    attr VARCHAR NOT NULL,
    detail VARCHAR NOT NULL,
    insert_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    update_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    study_time TIMESTAMP WITH TIME ZONE NULL,
    learned_time VARCHAR DEFAULT '0' NOT NULL
);

-- 创建索引
CREATE INDEX idx_words_word ON words(word);
CREATE INDEX idx_words_study_time ON words(study_time);
CREATE INDEX idx_words_learned_time ON words(learned_time);
CREATE INDEX idx_words_insert_time ON words(insert_time);

-- 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_time_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.update_time = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 创建更新时间触发器
DROP TRIGGER IF EXISTS update_words_updated_time ON words;
CREATE TRIGGER update_words_updated_time
    BEFORE UPDATE ON words
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_time_column();

-- 插入测试数据
INSERT INTO words (id, word, attr, detail) VALUES
('test1', 'test', 'n.', '测试，检验'),
('test2', 'example', 'n.', '示例，例子'),
('test3', 'sample', 'n.', '样本，样品'),
('test4', 'mock', 'n.', '模拟，仿制'),
('test5', 'unit', 'n.', '单元，单位'),
('test6', 'integration', 'n.', '集成，整合'),
('test7', 'property', 'n.', '属性，特性'),
('test8', 'hypothesis', 'n.', '假设，假说'),
('test9', 'assertion', 'n.', '断言，声明'),
('test10', 'validation', 'n.', '验证，确认');

-- 授予test_user对表的权限
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO test_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO test_user;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO test_user;

-- =====================================================
-- 4.3 生产环境表结构 (在word_learning_prod数据库中执行)
-- =====================================================

\c word_learning_prod;

-- 创建words表
DROP TABLE IF EXISTS words CASCADE;
CREATE TABLE words (
    id VARCHAR PRIMARY KEY,
    word VARCHAR NOT NULL,
    attr VARCHAR NOT NULL,
    detail VARCHAR NOT NULL,
    insert_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    update_time TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL,
    study_time TIMESTAMP WITH TIME ZONE NULL,
    learned_time VARCHAR DEFAULT '0' NOT NULL
);

-- 创建索引
CREATE INDEX idx_words_word ON words(word);
CREATE INDEX idx_words_study_time ON words(study_time);
CREATE INDEX idx_words_learned_time ON words(learned_time);
CREATE INDEX idx_words_insert_time ON words(insert_time);

-- 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_time_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.update_time = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 创建更新时间触发器
DROP TRIGGER IF EXISTS update_words_updated_time ON words;
CREATE TRIGGER update_words_updated_time
    BEFORE UPDATE ON words
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_time_column();

-- 生产环境不插入示例数据，保持表为空
-- 生产数据应通过数据迁移或管理界面添加

-- 授予prod_user对表的权限
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO prod_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO prod_user;
GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO prod_user;

-- =====================================================
-- 5. 验证脚本
-- =====================================================

-- 验证开发环境
\c word_learning_dev;
SELECT 'Development Environment (word_learning_dev)' as environment;
SELECT COUNT(*) as word_count FROM words;
SELECT 'Sample words:' as info;
SELECT id, word, attr, detail FROM words LIMIT 3;
\dt

-- 验证测试环境
\c word_learning_test;
SELECT 'Testing Environment (word_learning_test)' as environment;
SELECT COUNT(*) as word_count FROM words;
SELECT 'Sample words:' as info;
SELECT id, word, attr, detail FROM words LIMIT 3;
\dt

-- 验证生产环境
\c word_learning_prod;
SELECT 'Production Environment (word_learning_prod)' as environment;
SELECT COUNT(*) as word_count FROM words;
\dt

-- =====================================================
-- 6. 使用说明
-- =====================================================

-- 执行此脚本的方法：
-- 1. 确保PostgreSQL服务正在运行
-- 2. 以postgres超级用户身份连接数据库
-- 3. 执行命令：\i /path/to/database_setup.sql
-- 
-- 或者使用命令行：
-- psql -U postgres -d postgres -f database_setup.sql
--
-- 注意事项：
-- - 此脚本会删除现有的同名数据库和用户，请谨慎使用
-- - 生产环境密码需要修改为安全的密码
-- - 根据实际需要调整数据库名称和用户权限
-- - LC_COLLATE和LC_CTYPE设置为'C'以避免编码问题

-- =====================================================
-- 脚本执行完成
-- =====================================================