import React, { useState, useRef } from 'react'
import { Handle, Position, NodeProps } from 'reactflow'
import {
  Box,
  VStack,
  HStack,
  Text,
  Badge,
  IconButton,
  useColorMode,
  Table,
  Thead,
  Tbody,
  Tr,
  Th,
  Td,
  Input,
  Checkbox,
  Menu,
  MenuButton,
  MenuList,
  MenuItem,
  MenuDivider,
  useOutsideClick,
  Accordion,
  AccordionItem,
  AccordionButton,
  AccordionPanel,
  AccordionIcon,
  SimpleGrid,
} from '@chakra-ui/react'
import {
  ViewIcon,
  CopyIcon,
  DeleteIcon,
  ChatIcon,
} from '@chakra-ui/icons'
import { FaEllipsisH } from 'react-icons/fa'

interface NodeData {
  label: string
  type: 'collector' | 'processor' | 'calculator' | 'storage' | 'reporter'
  status: 'success' | 'warning' | 'error' | 'running'
  inputs: string[]
  outputs: string[]
  config: Record<string, any>
}

const CustomNode: React.FC<NodeProps<NodeData>> = ({ data, selected }) => {
  const { colorMode } = useColorMode()

  const [isMenuOpen, setIsMenuOpen] = useState(false)
  const menuRef = useRef<HTMLDivElement>(null)

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success': return 'green'
      case 'warning': return 'yellow'
      case 'error': return 'red'
      case 'running': return 'blue'
      default: return 'gray'
    }
  }

  const getTypeColor = (type: string) => {
    switch (type) {
      case 'collector': return 'blue'
      case 'processor': return 'green'
      case 'calculator': return 'purple'
      case 'storage': return 'orange'
      case 'reporter': return 'teal'
      default: return 'gray'
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'success': return '●'
      case 'warning': return '●'
      case 'error': return '●'
      case 'running': return '●'
      default: return '○'
    }
  }

  const hasConfig = Object.keys(data.config).length > 0
  const hasPreview = data.outputs.length > 0

  // 菜单处理函数
  const handleCopyNode = () => {
    // TODO: 实现复制节点功能
    console.log('复制节点:', data.label)
  }

  const handleOpenLogs = () => {
    // TODO: 实现打开日志窗口功能
    console.log('打开日志窗口:', data.label)
  }

  const handlePluginHelp = () => {
    // TODO: 实现查看插件问答功能
    console.log('查看插件问答:', data.label)
  }

  const handleDeleteNode = () => {
    // TODO: 实现删除节点功能
    console.log('删除节点:', data.label)
  }

  // 外部点击关闭菜单
  useOutsideClick({
    ref: menuRef,
    handler: () => setIsMenuOpen(false),
  })

  return (
    <Box
      minW="240px"
      bg={colorMode === 'light' ? 'white' : 'gray.800'}
      border="2px"
      borderColor={selected ? 'brand.500' : 'gray.200'}
      borderRadius="lg"
      shadow="md"
      _hover={{ shadow: 'lg' }}
    >
      {/* Header Row */}
      <HStack
        px={2}
        py={1}
        justify="space-between"
        borderBottom="1px"
        borderColor="gray.200"
        bg={colorMode === 'light' ? 'gray.50' : 'gray.700'}
        borderTopRadius="lg"
      >
        <HStack spacing={2}>
          <Text
            color={getStatusColor(data.status)}
            fontSize="lg"
            fontWeight="bold"
          >
            {getStatusIcon(data.status)}
          </Text>
          <Text fontWeight="bold" fontSize="sm" display="flex" alignItems="center">
            {data.label}
            <Badge colorScheme={getTypeColor(data.type)} size="sm" ml={2}>
                {data.type}
            </Badge>
          </Text>
        </HStack>
        <Box ref={menuRef}>
          <Menu isOpen={isMenuOpen} onClose={() => setIsMenuOpen(false)}>
            <MenuButton
              as={IconButton}
              aria-label="More options"
              icon={<FaEllipsisH />}
              size="xs"
              variant="ghost"
              onClick={() => setIsMenuOpen(!isMenuOpen)}
            />
            <MenuList>
              <MenuItem icon={<CopyIcon />} onClick={handleCopyNode}>
                复制一个
              </MenuItem>
              <MenuItem icon={<ViewIcon />} onClick={handleOpenLogs}>
                打开日志窗口
              </MenuItem>
              <MenuItem icon={<ChatIcon />} onClick={handlePluginHelp}>
                查看插件问答
              </MenuItem>
              <MenuDivider />
              <MenuItem icon={<DeleteIcon />} onClick={handleDeleteNode} color="red.500">
                删除节点
              </MenuItem>
            </MenuList>
          </Menu>
        </Box>
      </HStack>

      {/* Connection Row */}
      <SimpleGrid 
        p={3} 
        spacing={4} 
        columns={2}
        onMouseDown={(e) => e.stopPropagation()}
        onTouchStart={(e) => e.stopPropagation()}
      >
        {/* Input Ports */}
        <VStack spacing={2} align="stretch" minW="120px" style={{ marginLeft: '-14px' }}>
          {data.inputs.map((input, index) => (
            <Box key={index} position="relative">
              <Handle
                type="target"
                position={Position.Left}
                id={input}
                style={{
                  background: '#3182ce',
                  width: '12px',
                  height: '12px',
                }}
              />
              <Text fontSize="xs" textAlign="left" color="blue.600" pl={4}>
                {input}
              </Text>
            </Box>
          ))}
        </VStack>

        {/* Output Ports */}
        <VStack spacing={2} align="stretch" minW="120px" style={{ marginRight: '-14px' }}>
          {data.outputs.map((output, index) => (
            <Box key={index} position="relative">
              <Handle
                type="source"
                position={Position.Right}
                id={output}
                style={{
                  background: '#38a169',
                  width: '12px',
                  height: '12px',
                }}
              />
              <Text fontSize="xs" textAlign="right" color="green.600" pr={4}>
                {output}
              </Text>
            </Box>
          ))}
        </VStack>
      </SimpleGrid>

      {/* Config and Preview Panels */}
      {(hasConfig || hasPreview) && (
        <Accordion 
          allowToggle 
          defaultIndex={[]}
          onMouseDown={(e) => e.stopPropagation()}
          onTouchStart={(e) => e.stopPropagation()}
        >
          {/* Config Panel */}
          {hasConfig && (
            <AccordionItem>
              <AccordionButton py={2} px={3}>
                <Box as="span" flex="1" textAlign="left" fontSize="sm" fontWeight="bold">
                  配置
                </Box>
                <AccordionIcon />
              </AccordionButton>
              <AccordionPanel pb={3} px={3}>
                <Table size="sm" variant="simple">
                  <Thead>
                    <Tr>
                      <Th fontSize="xs">参数</Th>
                      <Th fontSize="xs">值</Th>
                    </Tr>
                  </Thead>
                  <Tbody>
                    {Object.entries(data.config).map(([key, value]) => (
                      <Tr key={key}>
                        <Td fontSize="xs">{key}</Td>
                        <Td fontSize="xs">
                          {typeof value === 'boolean' ? (
                            <Checkbox isChecked={value} isReadOnly />
                          ) : typeof value === 'string' ? (
                            <Input size="xs" value={value} isReadOnly />
                          ) : (
                            <Text fontSize="xs">{JSON.stringify(value)}</Text>
                          )}
                        </Td>
                      </Tr>
                    ))}
                  </Tbody>
                </Table>
              </AccordionPanel>
            </AccordionItem>
          )}

          {/* Preview Panel */}
          {hasPreview && (
            <AccordionItem>
              <AccordionButton py={2} px={3}>
                <Box as="span" flex="1" textAlign="left" fontSize="sm" fontWeight="bold">
                  预览
                </Box>
                <AccordionIcon />
              </AccordionButton>
              <AccordionPanel pb={3} px={3}>
                <Box
                  p={2}
                  bg={colorMode === 'light' ? 'gray.50' : 'gray.700'}
                  borderRadius="md"
                  border="1px"
                  borderColor="gray.200"
                  minH="60px"
                >
                  <Text fontSize="xs" color="gray.500">
                    {data.outputs.join(', ')} 数据将在这里显示
                  </Text>
                </Box>
              </AccordionPanel>
            </AccordionItem>
          )}
        </Accordion>
      )}


    </Box>
  )
}

export default CustomNode
