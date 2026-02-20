/**
 * @AI_Context_Anchor
 * [Goal]: 检测英文与中文翻译文件的同步状态
 * [Strategy]: 比较两个语言目录下的 JSON 文件，找出差异
 * [I/O]: 读取文件系统 -> 输出对比报告
 * [Constraint]: 仅对比顶层键结构，不深入嵌套
 */

const fs = require('fs');
const path = require('path');

const LOCALES_DIR = path.join(__dirname, '../apps/frontend/src/shared/i18n/locales');
const EN_DIR = path.join(LOCALES_DIR, 'en');
const ZH_DIR = path.join(LOCALES_DIR, 'zh');

// 获取目录中的所有 JSON 文件
function getJsonFiles(dir) {
  if (!fs.existsSync(dir)) {
    return [];
  }
  return fs.readdirSync(dir)
    .filter(file => file.endsWith('.json'))
    .sort();
}

// 读取并解析 JSON 文件
function readJsonFile(filePath) {
  try {
    const content = fs.readFileSync(filePath, 'utf8');
    return JSON.parse(content);
  } catch (error) {
    console.error(`❌ 读取文件失败: ${filePath}`);
    return null;
  }
}

// 获取对象的所有顶层键
function getTopLevelKeys(obj) {
  return obj ? Object.keys(obj).sort() : [];
}

// 比较两个文件的顶层键
function compareKeys(enKeys, zhKeys, fileName) {
  const enSet = new Set(enKeys);
  const zhSet = new Set(zhKeys);
  
  const missingInZh = enKeys.filter(k => !zhSet.has(k));
  const extraInZh = zhKeys.filter(k => !enSet.has(k));
  
  if (missingInZh.length === 0 && extraInZh.length === 0) {
    return { status: '✅', missing: [], extra: [] };
  }
  
  return {
    status: missingInZh.length > 0 ? '❌' : '⚠️',
    missing: missingInZh,
    extra: extraInZh
  };
}

function main() {
  console.log('🔍 检查 i18n 翻译同步状态...\n');
  
  const enFiles = getJsonFiles(EN_DIR);
  const zhFiles = getJsonFiles(ZH_DIR);
  
  // 检查文件是否存在差异
  const missingFiles = enFiles.filter(f => !zhFiles.includes(f));
  const extraFiles = zhFiles.filter(f => !enFiles.includes(f));
  
  if (missingFiles.length > 0) {
    console.log('❌ 中文翻译缺失以下文件:');
    missingFiles.forEach(f => console.log(`   - ${f}`));
    console.log('');
  }
  
  if (extraFiles.length > 0) {
    console.log('⚠️  中文翻译有额外文件:');
    extraFiles.forEach(f => console.log(`   - ${f}`));
    console.log('');
  }
  
  // 检查共同文件的键同步
  const commonFiles = enFiles.filter(f => zhFiles.includes(f));
  let totalIssues = 0;
  
  console.log('📋 文件键对比:\n');
  
  commonFiles.forEach(fileName => {
    const enData = readJsonFile(path.join(EN_DIR, fileName));
    const zhData = readJsonFile(path.join(ZH_DIR, fileName));
    
    if (!enData || !zhData) return;
    
    const enKeys = getTopLevelKeys(enData);
    const zhKeys = getTopLevelKeys(zhData);
    
    const result = compareKeys(enKeys, zhKeys, fileName);
    
    if (result.status === '✅') {
      console.log(`${result.status} ${fileName}: 键完全同步`);
    } else {
      console.log(`${result.status} ${fileName}:`);
      if (result.missing.length > 0) {
        console.log(`   缺失键: ${result.missing.join(', ')}`);
        totalIssues += result.missing.length;
      }
      if (result.extra.length > 0) {
        console.log(`   多余键: ${result.extra.join(', ')}`);
      }
    }
  });
  
  console.log('\n' + '='.repeat(50));
  
  if (totalIssues === 0 && missingFiles.length === 0) {
    console.log('✅ 所有翻译文件同步完成！');
    return 0;
  } else {
    console.log(`⚠️  发现 ${totalIssues} 个键缺失，${missingFiles.length} 个文件缺失`);
    console.log('\n💡 提示: 使用 git fetch upstream && git merge upstream/master 获取最新更新');
    return 1;
  }
}

main();