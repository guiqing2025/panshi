import React, { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  LinearProgress,
  Alert,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Stepper,
  Step,
  StepLabel,
  StepContent,
  Badge,
  Tooltip,
  IconButton,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  CheckCircle as CheckCircleIcon,
  RadioButtonUnchecked as RadioButtonUncheckedIcon,
  PlayArrow as PlayIcon,
  Pause as PauseIcon,
  Stop as StopIcon,
  Refresh as RefreshIcon,
  Download as DownloadIcon,
  Share as ShareIcon,
  Edit as EditIcon,
  Info as InfoIcon,
  Warning as WarningIcon,
  CheckCircleOutline as CheckCircleOutlineIcon,
  Schedule as ScheduleIcon,
  Person as PersonIcon,
  Timeline as TimelineIcon,
  Assessment as AssessmentIcon,
  Build as BuildIcon,
  List as ListIcon,
  TrendingUp as TrendingUpIcon,
} from '@mui/icons-material';
import { styled } from '@mui/material/styles';

// 类型定义
interface SkillStep {
  id: string;
  title: string;
  description: string;
  action: string;
  tools: string[];
  expected_outcome: string;
  estimated_time?: string;
  dependencies: string[];
  priority: 'critical' | 'high' | 'medium' | 'low';
  status: string;
}

interface SkillTool {
  name: string;
  type: string;
  description: string;
  usage: string;
  requirements: string[];
  examples: string[];
}

interface SkillMetric {
  name: string;
  value: string | number;
  unit?: string;
  target?: string | number;
  status: string;
  description: string;
}

interface SkillChecklist {
  id: string;
  title: string;
  description: string;
  required: boolean;
  completed: boolean;
  evidence?: string;
}

interface SkillOutput {
  skill_id: string;
  skill_name: string;
  skill_type: string;
  description: string;
  objective: string;
  steps: SkillStep[];
  tools: SkillTool[];
  metrics: SkillMetric[];
  checklist: SkillChecklist[];
  created_at: string;
  updated_at: string;
  version: string;
  author: string;
  context: Record<string, any>;
  sources: Array<Record<string, any>>;
  tags: string[];
  estimated_duration?: string;
  difficulty_level: string;
  prerequisites: string[];
  success_criteria: string[];
  risk_factors: string[];
  mitigation_strategies: string[];
}

interface SkillDisplayProps {
  skillOutput: SkillOutput;
  onExecute?: (skillId: string) => void;
  onEdit?: (skillId: string) => void;
  onShare?: (skillId: string) => void;
  onDownload?: (skillId: string) => void;
  showActions?: boolean;
}

// 样式组件
const SkillCard = styled(Card)(({ theme }) => ({
  marginBottom: theme.spacing(2),
  borderRadius: theme.spacing(2),
  boxShadow: theme.shadows[4],
}));

const SkillHeader = styled(Box)(({ theme }) => ({
  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  color: 'white',
  padding: theme.spacing(3),
  borderRadius: `${theme.spacing(2)} ${theme.spacing(2)} 0 0`,
}));

const PriorityChip = styled(Chip)<{ priority: string }>(({ theme, priority }) => {
  const colors = {
    critical: theme.palette.error.main,
    high: theme.palette.warning.main,
    medium: theme.palette.info.main,
    low: theme.palette.success.main,
  };
  return {
    backgroundColor: colors[priority as keyof typeof colors] || theme.palette.grey[500],
    color: 'white',
    fontWeight: 'bold',
  };
});

const StatusChip = styled(Chip)<{ status: string }>(({ theme, status }) => {
  const colors = {
    completed: theme.palette.success.main,
    in_progress: theme.palette.warning.main,
    pending: theme.palette.grey[500],
    failed: theme.palette.error.main,
  };
  return {
    backgroundColor: colors[status as keyof typeof colors] || theme.palette.grey[500],
    color: 'white',
  };
});

const SkillDisplay: React.FC<SkillDisplayProps> = ({
  skillOutput,
  onExecute,
  onEdit,
  onShare,
  onDownload,
  showActions = true,
}) => {
  const [expandedSection, setExpandedSection] = useState<string | false>('overview');
  const [executionDialog, setExecutionDialog] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);

  const handleSectionChange = (section: string) => (event: React.SyntheticEvent, isExpanded: boolean) => {
    setExpandedSection(isExpanded ? section : false);
  };

  const handleExecute = () => {
    if (onExecute) {
      onExecute(skillOutput.skill_id);
    }
    setExecutionDialog(true);
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'critical':
        return <WarningIcon color="error" />;
      case 'high':
        return <WarningIcon color="warning" />;
      case 'medium':
        return <InfoIcon color="info" />;
      case 'low':
        return <CheckCircleOutlineIcon color="success" />;
      default:
        return <InfoIcon />;
    }
  };

  const getDifficultyColor = (level: string) => {
    switch (level) {
      case 'high':
        return 'error';
      case 'medium':
        return 'warning';
      case 'low':
        return 'success';
      default:
        return 'info';
    }
  };

  return (
    <Box>
      {/* 技能头部信息 */}
      <SkillCard>
        <SkillHeader>
          <Box display="flex" justifyContent="space-between" alignItems="flex-start">
            <Box>
              <Typography variant="h4" gutterBottom>
                {skillOutput.skill_name}
              </Typography>
              <Typography variant="subtitle1" sx={{ opacity: 0.9 }}>
                {skillOutput.description}
              </Typography>
              <Box display="flex" gap={1} mt={2}>
                <Chip
                  label={skillOutput.skill_type}
                  color="primary"
                  variant="outlined"
                  sx={{ color: 'white', borderColor: 'white' }}
                />
                <Chip
                  label={skillOutput.difficulty_level}
                  color={getDifficultyColor(skillOutput.difficulty_level) as any}
                  variant="outlined"
                  sx={{ color: 'white', borderColor: 'white' }}
                />
                {skillOutput.estimated_duration && (
                  <Chip
                    icon={<ScheduleIcon />}
                    label={skillOutput.estimated_duration}
                    variant="outlined"
                    sx={{ color: 'white', borderColor: 'white' }}
                  />
                )}
              </Box>
            </Box>
            {showActions && (
              <Box display="flex" gap={1}>
                <Tooltip title="执行技能">
                  <IconButton onClick={handleExecute} sx={{ color: 'white' }}>
                    <PlayIcon />
                  </IconButton>
                </Tooltip>
                {onEdit && (
                  <Tooltip title="编辑技能">
                    <IconButton onClick={() => onEdit(skillOutput.skill_id)} sx={{ color: 'white' }}>
                      <EditIcon />
                    </IconButton>
                  </Tooltip>
                )}
                {onShare && (
                  <Tooltip title="分享技能">
                    <IconButton onClick={() => onShare(skillOutput.skill_id)} sx={{ color: 'white' }}>
                      <ShareIcon />
                    </IconButton>
                  </Tooltip>
                )}
                {onDownload && (
                  <Tooltip title="下载技能">
                    <IconButton onClick={() => onDownload(skillOutput.skill_id)} sx={{ color: 'white' }}>
                      <DownloadIcon />
                    </IconButton>
                  </Tooltip>
                )}
              </Box>
            )}
          </Box>
        </SkillHeader>

        <CardContent>
          {/* 目标 */}
          <Box mb={3}>
            <Typography variant="h6" gutterBottom color="primary">
              🎯 技能目标
            </Typography>
            <Typography variant="body1">
              {skillOutput.objective}
            </Typography>
          </Box>

          {/* 标签 */}
          {skillOutput.tags.length > 0 && (
            <Box mb={3}>
              <Typography variant="h6" gutterBottom color="primary">
                🏷️ 标签
              </Typography>
              <Box display="flex" flexWrap="wrap" gap={1}>
                {skillOutput.tags.map((tag, index) => (
                  <Chip key={index} label={tag} size="small" />
                ))}
              </Box>
            </Box>
          )}

          {/* 前置条件 */}
          {skillOutput.prerequisites.length > 0 && (
            <Box mb={3}>
              <Typography variant="h6" gutterBottom color="primary">
                📋 前置条件
              </Typography>
              <List dense>
                {skillOutput.prerequisites.map((prereq, index) => (
                  <ListItem key={index}>
                    <ListItemIcon>
                      <CheckCircleOutlineIcon color="info" />
                    </ListItemIcon>
                    <ListItemText primary={prereq} />
                  </ListItem>
                ))}
              </List>
            </Box>
          )}
        </CardContent>
      </SkillCard>

      {/* 可折叠部分 */}
      <Accordion expanded={expandedSection === 'steps'} onChange={handleSectionChange('steps')}>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Box display="flex" alignItems="center" gap={1}>
            <TimelineIcon color="primary" />
            <Typography variant="h6">实施步骤</Typography>
            <Badge badgeContent={skillOutput.steps.length} color="primary" />
          </Box>
        </AccordionSummary>
        <AccordionDetails>
          <Stepper orientation="vertical">
            {skillOutput.steps.map((step, index) => (
              <Step key={step.id} active={index === currentStep}>
                <StepLabel
                  optional={
                    <Box display="flex" gap={1} alignItems="center">
                      <PriorityChip
                        priority={step.priority}
                        label={step.priority}
                        size="small"
                        icon={getPriorityIcon(step.priority)}
                      />
                      {step.estimated_time && (
                        <Chip
                          icon={<ScheduleIcon />}
                          label={step.estimated_time}
                          size="small"
                          variant="outlined"
                        />
                      )}
                    </Box>
                  }
                >
                  {step.title}
                </StepLabel>
                <StepContent>
                  <Typography variant="body2" color="text.secondary" paragraph>
                    {step.description}
                  </Typography>
                  <Typography variant="subtitle2" gutterBottom>
                    具体行动：
                  </Typography>
                  <Typography variant="body2" paragraph>
                    {step.action}
                  </Typography>
                  {step.tools.length > 0 && (
                    <>
                      <Typography variant="subtitle2" gutterBottom>
                        所需工具：
                      </Typography>
                      <Box display="flex" flexWrap="wrap" gap={1} mb={2}>
                        {step.tools.map((tool, toolIndex) => (
                          <Chip key={toolIndex} label={tool} size="small" icon={<BuildIcon />} />
                        ))}
                      </Box>
                    </>
                  )}
                  <Typography variant="subtitle2" gutterBottom>
                    预期结果：
                  </Typography>
                  <Typography variant="body2" paragraph>
                    {step.expected_outcome}
                  </Typography>
                  {step.dependencies.length > 0 && (
                    <>
                      <Typography variant="subtitle2" gutterBottom>
                        依赖步骤：
                      </Typography>
                      <Typography variant="body2">
                        {step.dependencies.join(', ')}
                      </Typography>
                    </>
                  )}
                </StepContent>
              </Step>
            ))}
          </Stepper>
        </AccordionDetails>
      </Accordion>

      {/* 工具 */}
      {skillOutput.tools.length > 0 && (
        <Accordion expanded={expandedSection === 'tools'} onChange={handleSectionChange('tools')}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Box display="flex" alignItems="center" gap={1}>
              <BuildIcon color="primary" />
              <Typography variant="h6">所需工具</Typography>
              <Badge badgeContent={skillOutput.tools.length} color="primary" />
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            {skillOutput.tools.map((tool, index) => (
              <Card key={index} sx={{ mb: 2 }}>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    {tool.name}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" paragraph>
                    {tool.description}
                  </Typography>
                  <Typography variant="subtitle2" gutterBottom>
                    使用方法：
                  </Typography>
                  <Typography variant="body2" paragraph>
                    {tool.usage}
                  </Typography>
                  {tool.requirements.length > 0 && (
                    <>
                      <Typography variant="subtitle2" gutterBottom>
                        使用要求：
                      </Typography>
                      <List dense>
                        {tool.requirements.map((req, reqIndex) => (
                          <ListItem key={reqIndex}>
                            <ListItemIcon>
                              <CheckCircleOutlineIcon color="info" />
                            </ListItemIcon>
                            <ListItemText primary={req} />
                          </ListItem>
                        ))}
                      </List>
                    </>
                  )}
                </CardContent>
              </Card>
            ))}
          </AccordionDetails>
        </Accordion>
      )}

      {/* 指标 */}
      {skillOutput.metrics.length > 0 && (
        <Accordion expanded={expandedSection === 'metrics'} onChange={handleSectionChange('metrics')}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Box display="flex" alignItems="center" gap={1}>
              <TrendingUpIcon color="primary" />
              <Typography variant="h6">关键指标</Typography>
              <Badge badgeContent={skillOutput.metrics.length} color="primary" />
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            {skillOutput.metrics.map((metric, index) => (
              <Card key={index} sx={{ mb: 2 }}>
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={1}>
                    <Typography variant="h6">
                      {metric.name}
                    </Typography>
                    <StatusChip status={metric.status} label={metric.status} />
                  </Box>
                  <Typography variant="h4" color="primary" gutterBottom>
                    {metric.value} {metric.unit}
                  </Typography>
                  {metric.target && (
                    <Typography variant="body2" color="text.secondary">
                      目标值：{metric.target} {metric.unit}
                    </Typography>
                  )}
                  <Typography variant="body2" color="text.secondary">
                    {metric.description}
                  </Typography>
                </CardContent>
              </Card>
            ))}
          </AccordionDetails>
        </Accordion>
      )}

      {/* 检查清单 */}
      {skillOutput.checklist.length > 0 && (
        <Accordion expanded={expandedSection === 'checklist'} onChange={handleSectionChange('checklist')}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Box display="flex" alignItems="center" gap={1}>
              <ListIcon color="primary" />
              <Typography variant="h6">检查清单</Typography>
              <Badge badgeContent={skillOutput.checklist.length} color="primary" />
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <List>
              {skillOutput.checklist.map((item, index) => (
                <ListItem key={item.id}>
                  <ListItemIcon>
                    {item.completed ? (
                      <CheckCircleIcon color="success" />
                    ) : (
                      <RadioButtonUncheckedIcon color="action" />
                    )}
                  </ListItemIcon>
                  <ListItemText
                    primary={item.title}
                    secondary={item.description}
                  />
                  {item.required && (
                    <Chip label="必需" size="small" color="error" />
                  )}
                </ListItem>
              ))}
            </List>
          </AccordionDetails>
        </Accordion>
      )}

      {/* 风险因素 */}
      {skillOutput.risk_factors.length > 0 && (
        <Accordion expanded={expandedSection === 'risks'} onChange={handleSectionChange('risks')}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Box display="flex" alignItems="center" gap={1}>
              <WarningIcon color="warning" />
              <Typography variant="h6">风险因素</Typography>
              <Badge badgeContent={skillOutput.risk_factors.length} color="warning" />
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <List>
              {skillOutput.risk_factors.map((risk, index) => (
                <ListItem key={index}>
                  <ListItemIcon>
                    <WarningIcon color="warning" />
                  </ListItemIcon>
                  <ListItemText primary={risk} />
                </ListItem>
              ))}
            </List>
            {skillOutput.mitigation_strategies.length > 0 && (
              <>
                <Divider sx={{ my: 2 }} />
                <Typography variant="h6" gutterBottom color="success">
                  缓解策略
                </Typography>
                <List>
                  {skillOutput.mitigation_strategies.map((strategy, index) => (
                    <ListItem key={index}>
                      <ListItemIcon>
                        <CheckCircleOutlineIcon color="success" />
                      </ListItemIcon>
                      <ListItemText primary={strategy} />
                    </ListItem>
                  ))}
                </List>
              </>
            )}
          </AccordionDetails>
        </Accordion>
      )}

      {/* 执行对话框 */}
      <Dialog open={executionDialog} onClose={() => setExecutionDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>执行技能：{skillOutput.skill_name}</DialogTitle>
        <DialogContent>
          <Typography variant="body1" paragraph>
            您即将执行此技能，请确认所有前置条件已满足。
          </Typography>
          <Box mt={2}>
            <Typography variant="h6" gutterBottom>
              执行进度
            </Typography>
            <LinearProgress variant="determinate" value={(currentStep / skillOutput.steps.length) * 100} />
            <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
              步骤 {currentStep + 1} / {skillOutput.steps.length}
            </Typography>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setExecutionDialog(false)}>取消</Button>
          <Button onClick={() => setExecutionDialog(false)} variant="contained">
            开始执行
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default SkillDisplay;
