-- =====================================================
-- 示例单词数据导入脚本
-- =====================================================
-- 此脚本用于向words表中导入更多的示例单词数据
-- 可以在任何环境中使用
-- =====================================================

-- 清空现有数据（可选，如果需要重新开始）
-- TRUNCATE TABLE words;

-- 插入编程相关单词
INSERT INTO words (id, word, attr, detail) VALUES
('prog1', 'algorithm', 'n.', '算法，运算法则'),
('prog2', 'function', 'n.', '函数，功能'),
('prog3', 'variable', 'n.', '变量，可变因素'),
('prog4', 'loop', 'n.', '循环，环路'),
('prog5', 'condition', 'n.', '条件，状况'),
('prog6', 'array', 'n.', '数组，阵列'),
('prog7', 'object', 'n.', '对象，物体'),
('prog8', 'class', 'n.', '类，等级'),
('prog9', 'method', 'n.', '方法，途径'),
('prog10', 'property', 'n.', '属性，性质')
ON CONFLICT (id) DO NOTHING;

-- 插入Web开发相关单词
INSERT INTO words (id, word, attr, detail) VALUES
('web1', 'server', 'n.', '服务器，服务员'),
('web2', 'client', 'n.', '客户端，客户'),
('web3', 'request', 'n.', '请求，要求'),
('web4', 'response', 'n.', '响应，回应'),
('web5', 'endpoint', 'n.', '端点，终点'),
('web6', 'middleware', 'n.', '中间件'),
('web7', 'router', 'n.', '路由器，路由'),
('web8', 'handler', 'n.', '处理器，处理程序'),
('web9', 'session', 'n.', '会话，期间'),
('web10', 'cookie', 'n.', '小甜饼，Cookie')
ON CONFLICT (id) DO NOTHING;

-- 插入数据库相关单词
INSERT INTO words (id, word, attr, detail) VALUES
('db1', 'table', 'n.', '表格，桌子'),
('db2', 'column', 'n.', '列，专栏'),
('db3', 'row', 'n.', '行，排'),
('db4', 'index', 'n.', '索引，指数'),
('db5', 'query', 'n.', '查询，疑问'),
('db6', 'transaction', 'n.', '事务，交易'),
('db7', 'schema', 'n.', '模式，架构'),
('db8', 'migration', 'n.', '迁移，移居'),
('db9', 'backup', 'n.', '备份，后援'),
('db10', 'restore', 'v.', '恢复，还原')
ON CONFLICT (id) DO NOTHING;

-- 插入常用英语单词
INSERT INTO words (id, word, attr, detail) VALUES
('common1', 'create', 'v.', '创建，创造'),
('common2', 'update', 'v.', '更新，升级'),
('common3', 'delete', 'v.', '删除，去掉'),
('common4', 'search', 'v.', '搜索，寻找'),
('common5', 'filter', 'v.', '过滤，筛选'),
('common6', 'sort', 'v.', '排序，分类'),
('common7', 'validate', 'v.', '验证，确认'),
('common8', 'process', 'v.', '处理，加工'),
('common9', 'generate', 'v.', '生成，产生'),
('common10', 'execute', 'v.', '执行，实施')
ON CONFLICT (id) DO NOTHING;

-- 插入学习相关单词
INSERT INTO words (id, word, attr, detail) VALUES
('learn1', 'study', 'v.', '学习，研究'),
('learn2', 'practice', 'v.', '练习，实践'),
('learn3', 'review', 'v.', '复习，回顾'),
('learn4', 'memorize', 'v.', '记忆，背诵'),
('learn5', 'understand', 'v.', '理解，明白'),
('learn6', 'knowledge', 'n.', '知识，学问'),
('learn7', 'skill', 'n.', '技能，技巧'),
('learn8', 'experience', 'n.', '经验，体验'),
('learn9', 'progress', 'n.', '进步，进展'),
('learn10', 'achievement', 'n.', '成就，成绩')
ON CONFLICT (id) DO NOTHING;

-- 验证导入结果
SELECT 
    '数据导入完成' as status,
    COUNT(*) as total_words,
    COUNT(CASE WHEN id LIKE 'prog%' THEN 1 END) as programming_words,
    COUNT(CASE WHEN id LIKE 'web%' THEN 1 END) as web_words,
    COUNT(CASE WHEN id LIKE 'db%' THEN 1 END) as database_words,
    COUNT(CASE WHEN id LIKE 'common%' THEN 1 END) as common_words,
    COUNT(CASE WHEN id LIKE 'learn%' THEN 1 END) as learning_words
FROM words;

-- 显示最近插入的单词
SELECT 
    word, 
    attr, 
    detail,
    insert_time
FROM words 
ORDER BY insert_time DESC 
LIMIT 10;