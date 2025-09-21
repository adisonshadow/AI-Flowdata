import React, { useState, useCallback, useMemo } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import ReactFlow, {
  Node,
  Edge,
  addEdge,
  Connection,
  useNodesState,
  useEdgesState,
  Controls,
  Background,
  MiniMap,
  NodeTypes,
} from 'reactflow'
import 'reactflow/dist/style.css'
import {
  Box,
  HStack,
  VStack,
  Button,
  Text,
  IconButton,
  useColorMode,
  useDisclosure,
  Drawer,
  DrawerBody,
  DrawerHeader,
  DrawerOverlay,
  DrawerContent,
  DrawerCloseButton,
  VStack as ChakraVStack,
  HStack as ChakraHStack,
  Badge,
  Divider,
  Input,
  InputGroup,
  InputLeftElement,
  useToast,
} from '@chakra-ui/react'
import {
  ChevronLeftIcon,
  SunIcon,
  MoonIcon,
  SettingsIcon,
  DownloadIcon,
  AddIcon,
  SearchIcon,
} from '@chakra-ui/icons'
import { FaPlay } from "react-icons/fa6";
import CustomNode from '../components/CustomNode'
import { mockPlugins } from '../data/mockPlugins'

const nodeTypes = {
  custom: CustomNode,
}

const FlowchartDesigner: React.FC = () => {
  const { projectId } = useParams()
  const navigate = useNavigate()
  const { colorMode, toggleColorMode } = useColorMode()
  const { isOpen, onOpen, onClose } = useDisclosure()
  const toast = useToast()

  const projectName = useMemo(() => {
    const projects = {
      '1': '销售数据分析',
      '2': '用户行为分析',
    }
    return projects[projectId as keyof typeof projects] || '未知项目'
  }, [projectId])

  const initialNodes: Node[] = [
    // 数据源节点 - 第一列
    {
      id: '1',
      type: 'custom',
      position: { x: 50, y: 80 },
      data: {
        label: '销售数据源',
        type: 'collector',
        status: 'success',
        inputs: [],
        outputs: ['销售数据'],
        config: { filePath: '/data/sales.csv', encoding: 'utf-8' },
      },
    },
    {
      id: '2',
      type: 'custom',
      position: { x: 50, y: 280 },
      data: {
        label: '客户数据源',
        type: 'collector',
        status: 'success',
        inputs: [],
        outputs: ['客户数据'],
        config: { filePath: '/data/customers.csv', encoding: 'utf-8' },
      },
    },
    {
      id: '3',
      type: 'custom',
      position: { x: 50, y: 480 },
      data: {
        label: '产品数据源',
        type: 'collector',
        status: 'success',
        inputs: [],
        outputs: ['产品数据'],
        config: { filePath: '/data/products.csv', encoding: 'utf-8' },
      },
    },

    // 数据处理节点 - 第二列
    {
      id: '4',
      type: 'custom',
      position: { x: 400, y: 80 },
      data: {
        label: '销售数据清洗',
        type: 'processor',
        status: 'success',
        inputs: ['销售数据'],
        outputs: ['清洗后销售数据', '异常数据'],
        config: { removeNulls: true, deduplicate: true, validateDates: true },
      },
    },
    {
      id: '5',
      type: 'custom',
      position: { x: 400, y: 280 },
      data: {
        label: '客户数据清洗',
        type: 'processor',
        status: 'success',
        inputs: ['客户数据'],
        outputs: ['清洗后客户数据', '无效客户'],
        config: { removeNulls: true, validateEmail: true, deduplicate: true },
      },
    },
    {
      id: '6',
      type: 'custom',
      position: { x: 400, y: 480 },
      data: {
        label: '产品数据清洗',
        type: 'processor',
        status: 'success',
        inputs: ['产品数据'],
        outputs: ['清洗后产品数据', '下架产品'],
        config: { removeNulls: true, filterActive: true },
      },
    },

    // 数据合并节点 - 第三列
    {
      id: '7',
      type: 'custom',
      position: { x: 750, y: 180 },
      data: {
        label: '销售客户合并',
        type: 'processor',
        status: 'success',
        inputs: ['清洗后销售数据', '清洗后客户数据'],
        outputs: ['销售客户数据', '未匹配销售', '未匹配客户'],
        config: { mergeType: 'left', keyColumns: ['customer_id'], strategy: 'keep_all' },
      },
    },
    {
      id: '8',
      type: 'custom',
      position: { x: 750, y: 380 },
      data: {
        label: '完整数据合并',
        type: 'processor',
        status: 'success',
        inputs: ['销售客户数据', '清洗后产品数据'],
        outputs: ['完整销售数据', '未匹配产品'],
        config: { mergeType: 'left', keyColumns: ['product_id'], strategy: 'keep_all' },
      },
    },

    // 计算分析节点 - 第四列
    {
      id: '9',
      type: 'custom',
      position: { x: 1100, y: 280 },
      data: {
        label: '销售统计分析',
        type: 'calculator',
        status: 'success',
        inputs: ['完整销售数据'],
        outputs: ['销售统计', '客户分析', '产品分析', '趋势分析'],
        config: { 
          metrics: ['sum', 'avg', 'count', 'min', 'max'],
          groupBy: ['customer_id', 'product_id', 'date'],
          timeSeries: true
        },
      },
    },

    // 数据存储节点 - 第五列
    {
      id: '10',
      type: 'custom',
      position: { x: 1450, y: 180 },
      data: {
        label: '统计结果存储',
        type: 'storage',
        status: 'success',
        inputs: ['销售统计', '客户分析', '产品分析'],
        outputs: [],
        config: { 
          database: 'analytics_db',
          tables: ['sales_stats', 'customer_analysis', 'product_analysis']
        },
      },
    },
    {
      id: '11',
      type: 'custom',
      position: { x: 1450, y: 380 },
      data: {
        label: '趋势数据存储',
        type: 'storage',
        status: 'success',
        inputs: ['趋势分析'],
        outputs: [],
        config: { 
          database: 'analytics_db',
          table: 'trend_analysis',
          timeSeries: true
        },
      },
    },

    // 报告生成节点 - 第六列
    {
      id: '12',
      type: 'custom',
      position: { x: 1800, y: 280 },
      data: {
        label: '销售分析报告',
        type: 'reporter',
        status: 'success',
        inputs: ['销售统计', '客户分析', '产品分析', '趋势分析'],
        outputs: ['分析报告', '图表数据', 'Excel报表'],
        config: { 
          template: 'sales_analysis',
          format: 'html',
          includeCharts: true,
          includeTables: true
        },
      },
    },
  ]

  const initialEdges: Edge[] = [
    // 数据源到清洗
    { id: 'e1-4', source: '1', target: '4', sourceHandle: '销售数据', targetHandle: '销售数据' },
    { id: 'e2-5', source: '2', target: '5', sourceHandle: '客户数据', targetHandle: '客户数据' },
    { id: 'e3-6', source: '3', target: '6', sourceHandle: '产品数据', targetHandle: '产品数据' },
    
    // 清洗到合并
    { id: 'e4-7', source: '4', target: '7', sourceHandle: '清洗后销售数据', targetHandle: '清洗后销售数据' },
    { id: 'e5-7', source: '5', target: '7', sourceHandle: '清洗后客户数据', targetHandle: '清洗后客户数据' },
    { id: 'e7-8', source: '7', target: '8', sourceHandle: '销售客户数据', targetHandle: '销售客户数据' },
    { id: 'e6-8', source: '6', target: '8', sourceHandle: '清洗后产品数据', targetHandle: '清洗后产品数据' },
    
    // 合并到分析
    { id: 'e8-9', source: '8', target: '9', sourceHandle: '完整销售数据', targetHandle: '完整销售数据' },
    
    // 分析到存储
    { id: 'e9-10', source: '9', target: '10', sourceHandle: '销售统计', targetHandle: '销售统计' },
    { id: 'e9-10-2', source: '9', target: '10', sourceHandle: '客户分析', targetHandle: '客户分析' },
    { id: 'e9-10-3', source: '9', target: '10', sourceHandle: '产品分析', targetHandle: '产品分析' },
    { id: 'e9-11', source: '9', target: '11', sourceHandle: '趋势分析', targetHandle: '趋势分析' },
    
    // 存储到报告 - 直接从分析节点连接到报告节点
    { id: 'e9-12-1', source: '9', target: '12', sourceHandle: '销售统计', targetHandle: '销售统计' },
    { id: 'e9-12-2', source: '9', target: '12', sourceHandle: '客户分析', targetHandle: '客户分析' },
    { id: 'e9-12-3', source: '9', target: '12', sourceHandle: '产品分析', targetHandle: '产品分析' },
    { id: 'e9-12-4', source: '9', target: '12', sourceHandle: '趋势分析', targetHandle: '趋势分析' },
  ]

  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes)
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges)
  const [searchTerm, setSearchTerm] = useState('')

  const onConnect = useCallback(
    (params: Connection) => setEdges((eds) => addEdge(params, eds)),
    [setEdges]
  )

  const handleAddNode = (plugin: any) => {
    const newNode: Node = {
      id: Date.now().toString(),
      type: 'custom',
      position: { x: Math.random() * 400 + 100, y: Math.random() * 300 + 100 },
      data: {
        label: plugin.name,
        type: plugin.type,
        status: 'warning',
        inputs: plugin.inputs || [],
        outputs: plugin.outputs || [],
        config: plugin.defaultConfig || {},
      },
    }
    setNodes((nds) => [...nds, newNode])
    toast({
      title: '节点已添加',
      description: `${plugin.name} 已添加到画布`,
      status: 'success',
      duration: 2000,
    })
  }

  const filteredPlugins = mockPlugins.filter(plugin =>
    plugin.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    plugin.description.toLowerCase().includes(searchTerm.toLowerCase())
  )

  const validationStatus = useMemo(() => {
    const hasErrors = nodes.some(node => node.data.status === 'error')
    const hasWarnings = nodes.some(node => node.data.status === 'warning')
    
    if (hasErrors) return { status: 'error', text: '配置错误', color: 'red' }
    if (hasWarnings) return { status: 'warning', text: '未配置完成', color: 'yellow' }
    return { status: 'success', text: '配置完成', color: 'green' }
  }, [nodes])

  return (
    <Box h="100vh" bg={colorMode === 'light' ? 'gray.50' : 'gray.900'}>
      {/* Header */}
      <Box
        bg={colorMode === 'light' ? 'white' : 'gray.800'}
        borderBottom="1px"
        borderColor={colorMode === 'light' ? 'gray.200' : 'gray.700'}
        px={6}
        py={3}
      >
        {/* Row 1 */}
        <HStack justify="space-between" mb={2}>
          <HStack spacing={4}>
            <Text fontSize="xl" fontWeight="bold" color={colorMode === 'light' ? 'gray.800' : 'white'}>
              FlowData
            </Text>
            <Text fontSize="lg" color="gray.500">
              {projectName}
            </Text>
          </HStack>
          <HStack spacing={3}>
            <IconButton
              aria-label="Toggle color mode"
              icon={colorMode === 'light' ? <MoonIcon /> : <SunIcon />}
              onClick={toggleColorMode}
              variant="ghost"
              size="sm"
            />
            <IconButton
              aria-label="Settings"
              icon={<SettingsIcon />}
              variant="ghost"
              size="sm"
            />
          </HStack>
        </HStack>
        
        {/* Row 2 */}
        <HStack justify="space-between">
          <HStack spacing={3}>
            <Button
              leftIcon={<ChevronLeftIcon />}
              variant="ghost"
              size="sm"
              onClick={() => navigate('/')}
            >
              返回
            </Button>
            <Button size="sm" variant="ghost">
              撤销
            </Button>
            <Button size="sm" variant="ghost">
              重做
            </Button>
            <Button
              leftIcon={<AddIcon />}
              size="sm"
              variant="ghost"
              onClick={onOpen}
            >
              添加节点
            </Button>
          </HStack>
          <HStack spacing={3}>
            <Badge colorScheme={validationStatus.color}>
              {validationStatus.text}
            </Badge>
            <Button
              leftIcon={<FaPlay />}
              size="sm"
              colorScheme="green"
            >
              执行
            </Button>
            <Button
              leftIcon={<DownloadIcon />}
              size="sm"
              colorScheme="blue"
            >
              部署
            </Button>
          </HStack>
        </HStack>
      </Box>

      {/* Main Content */}
      <Box h="calc(100vh - 120px)" position="relative">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          nodeTypes={nodeTypes}
          fitView
          fitViewOptions={{ padding: 0.1 }}
          defaultViewport={{ x: 0, y: 0, zoom: 0.8 }}
        >
          <Background />
          <Controls />
          <MiniMap />
        </ReactFlow>


      </Box>

      {/* Plugin Library Drawer */}
      <Drawer isOpen={isOpen} placement="right" onClose={onClose} size="md">
        <DrawerOverlay />
        <DrawerContent>
          <DrawerCloseButton />
          <DrawerHeader>插件库</DrawerHeader>
          <DrawerBody>
            <VStack spacing={4} align="stretch">
              <InputGroup>
                <InputLeftElement>
                  <SearchIcon />
                </InputLeftElement>
                <Input
                  placeholder="搜索插件..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
              </InputGroup>
              
              <Divider />
              
              <ChakraVStack spacing={3} align="stretch" maxH="70vh" overflowY="auto">
                {filteredPlugins.map((plugin) => (
                  <Box
                    key={plugin.id}
                    p={4}
                    border="1px"
                    borderColor="gray.200"
                    borderRadius="md"
                    cursor="pointer"
                    _hover={{ bg: 'gray.50' }}
                    onClick={() => handleAddNode(plugin)}
                  >
                    <HStack justify="space-between" mb={2}>
                      <Text fontWeight="bold">{plugin.name}</Text>
                      <Badge colorScheme={plugin.type === 'collector' ? 'blue' : 
                                        plugin.type === 'processor' ? 'green' : 
                                        plugin.type === 'calculator' ? 'purple' : 
                                        plugin.type === 'storage' ? 'orange' : 'gray'}>
                        {plugin.type}
                      </Badge>
                    </HStack>
                    <Text fontSize="sm" color="gray.600" mb={2}>
                      {plugin.description}
                    </Text>
                    <HStack spacing={2}>
                      {plugin.inputs.map((input: string) => (
                        <Badge key={input} size="sm" variant="outline" colorScheme="blue">
                          {input}
                        </Badge>
                      ))}
                      <Text fontSize="xs" color="gray.500">→</Text>
                      {plugin.outputs.map((output: string) => (
                        <Badge key={output} size="sm" variant="outline" colorScheme="green">
                          {output}
                        </Badge>
                      ))}
                    </HStack>
                  </Box>
                ))}
              </ChakraVStack>
            </VStack>
          </DrawerBody>
        </DrawerContent>
      </Drawer>
    </Box>
  )
}

export default FlowchartDesigner
