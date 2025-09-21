import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Box,
  Container,
  Heading,
  Button,
  VStack,
  HStack,
  Text,
  useDisclosure,
  Modal,
  ModalOverlay,
  ModalContent,
  ModalHeader,
  ModalBody,
  ModalFooter,
  FormControl,
  FormLabel,
  Input,
  Textarea,
  SimpleGrid,
  Card,
  CardBody,
  CardHeader,
  CardFooter,
  Badge,
  IconButton,
  useColorMode,
} from '@chakra-ui/react'
import { AddIcon, SunIcon, MoonIcon, EditIcon, DeleteIcon } from '@chakra-ui/icons'

interface Project {
  id: string
  name: string
  description: string
  createdAt: string
  updatedAt: string
  nodeCount: number
}

const ProjectList: React.FC = () => {
  const navigate = useNavigate()
  const { colorMode, toggleColorMode } = useColorMode()
  const { isOpen, onOpen, onClose } = useDisclosure()
  const [projects, setProjects] = useState<Project[]>([
    {
      id: '1',
      name: '销售数据分析',
      description: '分析销售数据趋势和客户行为',
      createdAt: '2024-01-15',
      updatedAt: '2024-01-20',
      nodeCount: 8,
    },
    {
      id: '2',
      name: '用户行为分析',
      description: '分析用户在产品中的行为模式',
      createdAt: '2024-01-10',
      updatedAt: '2024-01-18',
      nodeCount: 12,
    },
  ])
  const [newProject, setNewProject] = useState({ name: '', description: '' })

  const handleCreateProject = () => {
    if (newProject.name.trim()) {
      const project: Project = {
        id: Date.now().toString(),
        name: newProject.name,
        description: newProject.description,
        createdAt: new Date().toISOString().split('T')[0],
        updatedAt: new Date().toISOString().split('T')[0],
        nodeCount: 0,
      }
      setProjects([...projects, project])
      setNewProject({ name: '', description: '' })
      onClose()
    }
  }

  const handleOpenDesigner = (projectId: string) => {
    navigate(`/designer/${projectId}`)
  }

  const handleDeleteProject = (projectId: string) => {
    setProjects(projects.filter(p => p.id !== projectId))
  }

  return (
    <Box minH="100vh" bg={colorMode === 'light' ? 'gray.50' : 'gray.900'}>
      <Container maxW="container.xl" py={8}>
        {/* Header */}
        <HStack justify="space-between" mb={8}>
          <Heading size="lg" color={colorMode === 'light' ? 'gray.800' : 'white'}>
            FlowData
          </Heading>
          <HStack spacing={4}>
            <IconButton
              aria-label="Toggle color mode"
              icon={colorMode === 'light' ? <MoonIcon /> : <SunIcon />}
              onClick={toggleColorMode}
              variant="ghost"
            />
            <Button leftIcon={<AddIcon />} colorScheme="brand" onClick={onOpen}>
              新建项目
            </Button>
          </HStack>
        </HStack>

        {/* Projects Grid */}
        <SimpleGrid columns={{ base: 1, md: 2, lg: 3 }} spacing={6}>
          {projects.map((project) => (
            <Card key={project.id} shadow="md" _hover={{ shadow: 'lg' }}>
              <CardHeader>
                <Heading size="md" mb={2}>
                  {project.name}
                </Heading>
                <Text color="gray.600" fontSize="sm">
                  {project.description}
                </Text>
              </CardHeader>
              <CardBody pt={0}>
                <VStack align="start" spacing={2}>
                  <HStack>
                    <Badge colorScheme="blue">节点: {project.nodeCount}</Badge>
                    <Badge colorScheme="green">已保存</Badge>
                  </HStack>
                  <Text fontSize="sm" color="gray.500">
                    创建于: {project.createdAt}
                  </Text>
                  <Text fontSize="sm" color="gray.500">
                    更新于: {project.updatedAt}
                  </Text>
                </VStack>
              </CardBody>
              <CardFooter pt={0}>
                <HStack spacing={2} w="full">
                  <Button
                    size="sm"
                    colorScheme="brand"
                    flex={1}
                    onClick={() => handleOpenDesigner(project.id)}
                  >
                    打开设计器
                  </Button>
                  <IconButton
                    aria-label="Edit project"
                    icon={<EditIcon />}
                    size="sm"
                    variant="ghost"
                  />
                  <IconButton
                    aria-label="Delete project"
                    icon={<DeleteIcon />}
                    size="sm"
                    variant="ghost"
                    colorScheme="red"
                    onClick={() => handleDeleteProject(project.id)}
                  />
                </HStack>
              </CardFooter>
            </Card>
          ))}
        </SimpleGrid>

        {/* Create Project Modal */}
        <Modal isOpen={isOpen} onClose={onClose}>
          <ModalOverlay />
          <ModalContent>
            <ModalHeader>创建新项目</ModalHeader>
            <ModalBody>
              <VStack spacing={4}>
                <FormControl>
                  <FormLabel>项目名称</FormLabel>
                  <Input
                    placeholder="输入项目名称"
                    value={newProject.name}
                    onChange={(e) => setNewProject({ ...newProject, name: e.target.value })}
                  />
                </FormControl>
                <FormControl>
                  <FormLabel>项目描述</FormLabel>
                  <Textarea
                    placeholder="输入项目描述"
                    value={newProject.description}
                    onChange={(e) => setNewProject({ ...newProject, description: e.target.value })}
                  />
                </FormControl>
              </VStack>
            </ModalBody>
            <ModalFooter>
              <Button variant="ghost" mr={3} onClick={onClose}>
                取消
              </Button>
              <Button colorScheme="brand" onClick={handleCreateProject}>
                创建
              </Button>
            </ModalFooter>
          </ModalContent>
        </Modal>
      </Container>
    </Box>
  )
}

export default ProjectList
