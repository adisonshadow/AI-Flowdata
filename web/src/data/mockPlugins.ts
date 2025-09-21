export interface MockPlugin {
  id: string
  name: string
  description: string
  type: 'collector' | 'processor' | 'calculator' | 'storage' | 'reporter'
  inputs: string[]
  outputs: string[]
  defaultConfig: Record<string, any>
}

export const mockPlugins: MockPlugin[] = [
  // 数据采集插件
  {
    id: 'csv-reader',
    name: 'CSV读取器',
    description: '从CSV文件读取数据',
    type: 'collector',
    inputs: [],
    outputs: ['数据'],
    defaultConfig: { filePath: '', encoding: 'utf-8', delimiter: ',' }
  },
  {
    id: 'json-reader',
    name: 'JSON读取器',
    description: '从JSON文件读取数据',
    type: 'collector',
    inputs: [],
    outputs: ['数据'],
    defaultConfig: { filePath: '', encoding: 'utf-8' }
  },
  {
    id: 'api-collector',
    name: 'API采集器',
    description: '从REST API获取数据',
    type: 'collector',
    inputs: [],
    outputs: ['数据'],
    defaultConfig: { url: '', method: 'GET', headers: {} }
  },
  {
    id: 'database-reader',
    name: '数据库读取器',
    description: '从数据库读取数据',
    type: 'collector',
    inputs: [],
    outputs: ['数据'],
    defaultConfig: { connectionString: '', query: '' }
  },

  // 数据处理插件
  {
    id: 'data-filter',
    name: '数据过滤器',
    description: '根据条件过滤数据',
    type: 'processor',
    inputs: ['数据'],
    outputs: ['过滤后数据'],
    defaultConfig: { condition: '', operator: 'equals' }
  },
  {
    id: 'data-transformer',
    name: '数据转换器',
    description: '转换数据格式和结构',
    type: 'processor',
    inputs: ['数据'],
    outputs: ['转换后数据'],
    defaultConfig: { transformations: [] }
  },
  {
    id: 'data-validator',
    name: '数据验证器',
    description: '验证数据完整性和格式',
    type: 'processor',
    inputs: ['数据'],
    outputs: ['验证后数据', '错误数据'],
    defaultConfig: { rules: [] }
  },
  {
    id: 'data-merger',
    name: '数据合并器',
    description: '合并多个数据源',
    type: 'processor',
    inputs: ['数据1', '数据2'],
    outputs: ['合并数据'],
    defaultConfig: { mergeType: 'inner', keyColumns: [] }
  },

  // 数据计算插件
  {
    id: 'statistics-calculator',
    name: '统计计算器',
    description: '计算基本统计指标',
    type: 'calculator',
    inputs: ['数据'],
    outputs: ['统计结果'],
    defaultConfig: { metrics: ['sum', 'avg', 'count', 'min', 'max'] }
  },
  {
    id: 'math-calculator',
    name: '数学计算器',
    description: '执行数学运算',
    type: 'calculator',
    inputs: ['数据'],
    outputs: ['计算结果'],
    defaultConfig: { operation: 'add', operand: 0 }
  },
  {
    id: 'aggregation-calculator',
    name: '聚合计算器',
    description: '按组聚合数据',
    type: 'calculator',
    inputs: ['数据'],
    outputs: ['聚合结果'],
    defaultConfig: { groupBy: [], aggregations: [] }
  },

  // 数据存储插件
  {
    id: 'csv-writer',
    name: 'CSV写入器',
    description: '将数据写入CSV文件',
    type: 'storage',
    inputs: ['数据'],
    outputs: [],
    defaultConfig: { filePath: '', encoding: 'utf-8', delimiter: ',' }
  },
  {
    id: 'json-writer',
    name: 'JSON写入器',
    description: '将数据写入JSON文件',
    type: 'storage',
    inputs: ['数据'],
    outputs: [],
    defaultConfig: { filePath: '', pretty: true }
  },
  {
    id: 'database-writer',
    name: '数据库写入器',
    description: '将数据写入数据库',
    type: 'storage',
    inputs: ['数据'],
    outputs: [],
    defaultConfig: { connectionString: '', tableName: '' }
  },

  // 报告生成插件
  {
    id: 'chart-generator',
    name: '图表生成器',
    description: '生成各种类型的图表',
    type: 'reporter',
    inputs: ['数据'],
    outputs: ['图表'],
    defaultConfig: { chartType: 'bar', title: '', xAxis: '', yAxis: '' }
  },
  {
    id: 'report-generator',
    name: '报告生成器',
    description: '生成数据分析报告',
    type: 'reporter',
    inputs: ['数据'],
    outputs: ['报告'],
    defaultConfig: { template: 'default', format: 'html' }
  },
  {
    id: 'dashboard-generator',
    name: '仪表板生成器',
    description: '生成交互式仪表板',
    type: 'reporter',
    inputs: ['数据'],
    outputs: ['仪表板'],
    defaultConfig: { layout: 'grid', widgets: [] }
  }
]
