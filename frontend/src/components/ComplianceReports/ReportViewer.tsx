import React, { useState, useEffect } from 'react';
import { format } from 'date-fns';
import { zhCN } from 'date-fns/locale';
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  Chip,
  IconButton,
  Tooltip,
  LinearProgress,
  CircularProgress,
  Alert,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Divider,
  Paper,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TableContainer,
  Table,
  TableHead,
  TableRow,
  TableCell,
  TableBody,
  TextField,
  Switch,
  FormControlLabel,
  Slider,
  Tabs,
  Tab,
  FormGroup,
  Checkbox,
  Stepper,
  Step,
  StepLabel,
  StepContent,
  Avatar,
  Badge,
  InputAdornment,
  Menu
} from '@mui/material';
import {
  Description as ReportIcon,
  Refresh as RefreshIcon,
  GetApp as GetAppIcon,
  Settings as SettingsIcon,
  Add as AddIcon,
  Delete as DeleteIcon,
  Visibility as VisibilityIcon,
  Edit as EditIcon,
  Save as SaveIcon,
  Cancel as CancelIcon,
  Download as DownloadIcon,
  Email as EmailIcon,
  Schedule as ScheduleIcon,
  CheckCircle as CheckCircleIcon,
  Error as ErrorIcon,
  Warning as WarningIcon,
  Info as InfoIcon,
  Preview as PreviewIcon,
  Share as ShareIcon,
  Print as PrintIcon,
  Star as StarIcon,
  StarBorder as StarBorderIcon,
  Bookmark as BookmarkIcon,
  BookmarkBorder as BookmarkBorderIcon,
  Person as PersonIcon,
  Visibility as ViewIcon,
  MoreVert as MoreIcon,
  Search as SearchIcon,
  Sort as SortIcon
} from '@mui/icons-material';

interface Report {
  id: string;
  title: string;
  description: string;
  type: 'compliance' | 'risk' | 'audit' | 'performance';
  format: 'pdf' | 'excel' | 'word';
  status: 'draft' | 'generating' | 'completed' | 'failed';
  createdAt: string;
  updatedAt: string;
  author: {
    id: string;
    name: string;
    avatar?: string;
  };
  size: number;
  pages?: number;
  tags: string[];
  isStarred: boolean;
  isBookmarked: boolean;
  downloadCount: number;
  shareCount: number;
  lastViewed?: string;
  thumbnail?: string;
}

interface ReportViewerProps {
  reports?: Report[];
  onView?: (report: Report) => void;
  onDownload?: (report: Report) => void;
  onShare?: (report: Report) => void;
  onEdit?: (report: Report) => void;
  onDelete?: (report: Report) => void;
  onStar?: (report: Report) => void;
  onBookmark?: (report: Report) => void;
}

const ReportViewer: React.FC<ReportViewerProps> = ({
  reports = [],
  onView,
  onDownload,
  onShare,
  onEdit,
  onDelete,
  onStar,
  onBookmark,
}) => {
  const [filteredReports, setFilteredReports] = useState<Report[]>(reports);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState<string>('all');
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [sortBy, setSortBy] = useState<string>('updatedAt');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [selectedReport, setSelectedReport] = useState<Report | null>(null);
  const [previewDialog, setPreviewDialog] = useState(false);
  const [contextMenu, setContextMenu] = useState<{
    mouseX: number;
    mouseY: number;
    report: Report;
  } | null>(null);
  const [loading, setLoading] = useState(false);

  // 模拟数据
  const mockReports: Report[] = [
    {
      id: '1',
      title: '2024年第一季度合规性报告',
      description: '包含合规性评估、风险分析和改进建议的详细报告',
      type: 'compliance',
      format: 'pdf',
      status: 'completed',
      createdAt: '2024-01-15T10:00:00Z',
      updatedAt: '2024-01-20T14:30:00Z',
      author: {
        id: 'user1',
        name: '张三',
        avatar: '/avatars/user1.jpg',
      },
      size: 2048576, // 2MB
      pages: 25,
      tags: ['合规性', 'Q1', '风险评估'],
      isStarred: true,
      isBookmarked: false,
      downloadCount: 15,
      shareCount: 3,
      lastViewed: '2024-01-22T09:15:00Z',
    },
    {
      id: '2',
      title: '数据安全风险评估报告',
      description: '针对数据安全风险的全面评估和缓解措施建议',
      type: 'risk',
      format: 'excel',
      status: 'completed',
      createdAt: '2024-01-10T08:00:00Z',
      updatedAt: '2024-01-18T16:45:00Z',
      author: {
        id: 'user2',
        name: '李四',
      },
      size: 1024000, // 1MB
      tags: ['数据安全', '风险评估', '安全策略'],
      isStarred: false,
      isBookmarked: true,
      downloadCount: 8,
      shareCount: 1,
    },
    {
      id: '3',
      title: '内部审计报告',
      description: '内部审计发现、建议和行动计划',
      type: 'audit',
      format: 'word',
      status: 'generating',
      createdAt: '2024-01-22T11:00:00Z',
      updatedAt: '2024-01-22T11:00:00Z',
      author: {
        id: 'user3',
        name: '王五',
      },
      size: 0,
      tags: ['内部审计', '审计发现'],
      isStarred: false,
      isBookmarked: false,
      downloadCount: 0,
      shareCount: 0,
    },
  ];

  useEffect(() => {
    setFilteredReports(mockReports);
  }, []);

  useEffect(() => {
    let filtered = [...reports];

    // 搜索过滤
    if (searchTerm) {
      filtered = filtered.filter(
        (report) =>
          report.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
          report.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
          report.tags.some((tag) => tag.toLowerCase().includes(searchTerm.toLowerCase()))
      );
    }

    // 类型过滤
    if (filterType !== 'all') {
      filtered = filtered.filter((report) => report.type === filterType);
    }

    // 状态过滤
    if (filterStatus !== 'all') {
      filtered = filtered.filter((report) => report.status === filterStatus);
    }

    // 排序
    filtered.sort((a, b) => {
      let aValue: any = a[sortBy as keyof Report];
      let bValue: any = b[sortBy as keyof Report];

      if (sortBy === 'author') {
        aValue = a.author.name;
        bValue = b.author.name;
      }

      if (typeof aValue === 'string' && typeof bValue === 'string') {
        return sortOrder === 'asc'
          ? aValue.localeCompare(bValue)
          : bValue.localeCompare(aValue);
      }

      if (typeof aValue === 'number' && typeof bValue === 'number') {
        return sortOrder === 'asc' ? aValue - bValue : bValue - aValue;
      }

      return 0;
    });

    setFilteredReports(filtered);
  }, [reports, searchTerm, filterType, filterStatus, sortBy, sortOrder]);

  const handleView = (report: Report) => {
    setSelectedReport(report);
    setPreviewDialog(true);
    if (onView) {
      onView(report);
    }
  };

  const handleDownload = (report: Report) => {
    if (onDownload) {
      onDownload(report);
    }
  };

  const handleShare = (report: Report) => {
    if (onShare) {
      onShare(report);
    }
  };

  const handleEdit = (report: Report) => {
    if (onEdit) {
      onEdit(report);
    }
  };

  const handleDelete = (report: Report) => {
    if (onDelete) {
      onDelete(report);
    }
  };

  const handleStar = (report: Report) => {
    if (onStar) {
      onStar(report);
    }
  };

  const handleBookmark = (report: Report) => {
    if (onBookmark) {
      onBookmark(report);
    }
  };

  const handleContextMenu = (event: React.MouseEvent, report: Report) => {
    event.preventDefault();
    setContextMenu({
      mouseX: event.clientX + 2,
      mouseY: event.clientY - 6,
      report,
    });
  };

  const handleCloseContextMenu = () => {
    setContextMenu(null);
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'success';
      case 'generating':
        return 'warning';
      case 'failed':
        return 'error';
      default:
        return 'default';
    }
  };

  const getStatusText = (status: string) => {
    switch (status) {
      case 'completed':
        return '已完成';
      case 'generating':
        return '生成中';
      case 'failed':
        return '失败';
      case 'draft':
        return '草稿';
      default:
        return status;
    }
  };

  const getTypeText = (type: string) => {
    switch (type) {
      case 'compliance':
        return '合规性报告';
      case 'risk':
        return '风险评估报告';
      case 'audit':
        return '审计报告';
      case 'performance':
        return '性能报告';
      default:
        return type;
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const ReportCard: React.FC<{ report: Report }> = ({ report }) => (
    <Card
      sx={{
        height: '100%',
        display: 'flex',
        flexDirection: 'column',
        cursor: 'pointer',
        transition: 'all 0.2s',
        '&:hover': {
          transform: 'translateY(-2px)',
          boxShadow: 4,
        },
      }}
      onContextMenu={(e) => handleContextMenu(e, report)}
    >
      <CardContent sx={{ flexGrow: 1 }}>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start" mb={2}>
          <Box display="flex" alignItems="center" flex={1}>
            <ReportIcon sx={{ mr: 1, color: 'primary.main' }} />
            <Box>
              <Typography variant="h6" noWrap>
                {report.title}
              </Typography>
              <Typography variant="body2" color="text.secondary" noWrap>
                {getTypeText(report.type)}
              </Typography>
            </Box>
          </Box>
          <Box display="flex" alignItems="center">
            <Chip
              label={getStatusText(report.status)}
              color={getStatusColor(report.status) as any}
              size="small"
              sx={{ mr: 1 }}
            />
            <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleStar(report); }}>
              {report.isStarred ? <StarIcon color="warning" /> : <StarBorderIcon />}
            </IconButton>
            <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleBookmark(report); }}>
              {report.isBookmarked ? <BookmarkIcon color="primary" /> : <BookmarkBorderIcon />}
            </IconButton>
          </Box>
        </Box>

        <Typography variant="body2" color="text.secondary" sx={{ mb: 2, minHeight: 40 }}>
          {report.description}
        </Typography>

        <Box display="flex" flexWrap="wrap" gap={0.5} mb={2}>
          {report.tags.map((tag) => (
            <Chip key={tag} label={tag} size="small" variant="outlined" />
          ))}
        </Box>

        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Box display="flex" alignItems="center">
            <Avatar sx={{ width: 24, height: 24, mr: 1 }}>
              {report.author.avatar ? (
                <img src={report.author.avatar} alt={report.author.name} />
              ) : (
                <PersonIcon fontSize="small" />
              )}
            </Avatar>
            <Typography variant="caption" color="text.secondary">
              {report.author.name}
            </Typography>
          </Box>
          <Typography variant="caption" color="text.secondary">
            {format(new Date(report.updatedAt), 'MM-dd HH:mm', { locale: zhCN })}
          </Typography>
        </Box>

        <Box display="flex" justifyContent="space-between" alignItems="center">
          <Box display="flex" alignItems="center" gap={2}>
            <Typography variant="caption" color="text.secondary">
              {formatFileSize(report.size)}
            </Typography>
            {report.pages && (
              <Typography variant="caption" color="text.secondary">
                {report.pages}页
              </Typography>
            )}
            <Typography variant="caption" color="text.secondary">
              {report.downloadCount}次下载
            </Typography>
          </Box>
          <Box display="flex" gap={0.5}>
            <Tooltip title="查看">
              <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleView(report); }}>
                <ViewIcon />
              </IconButton>
            </Tooltip>
            <Tooltip title="下载">
              <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleDownload(report); }}>
                <DownloadIcon />
              </IconButton>
            </Tooltip>
            <Tooltip title="分享">
              <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleShare(report); }}>
                <ShareIcon />
              </IconButton>
            </Tooltip>
            <Tooltip title="更多">
              <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleContextMenu(e, report); }}>
                <MoreIcon />
              </IconButton>
            </Tooltip>
          </Box>
        </Box>
      </CardContent>
    </Card>
  );

  return (
    <Box>
      {/* 搜索和过滤栏 */}
      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Box display="flex" alignItems="center" gap={2} mb={2}>
            <ReportIcon sx={{ fontSize: 32 }} />
            <Typography variant="h4">报告查看器</Typography>
            <Box flex={1} />
            <Button
              variant={viewMode === 'grid' ? 'contained' : 'outlined'}
              size="small"
              onClick={() => setViewMode('grid')}
            >
              网格视图
            </Button>
            <Button
              variant={viewMode === 'list' ? 'contained' : 'outlined'}
              size="small"
              onClick={() => setViewMode('list')}
            >
              列表视图
            </Button>
          </Box>

          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                placeholder="搜索报告..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <SearchIcon />
                    </InputAdornment>
                  ),
                }}
              />
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>类型</InputLabel>
                <Select
                  value={filterType}
                  onChange={(e) => setFilterType(e.target.value)}
                >
                  <MenuItem value="all">全部</MenuItem>
                  <MenuItem value="compliance">合规性报告</MenuItem>
                  <MenuItem value="risk">风险评估报告</MenuItem>
                  <MenuItem value="audit">审计报告</MenuItem>
                  <MenuItem value="performance">性能报告</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>状态</InputLabel>
                <Select
                  value={filterStatus}
                  onChange={(e) => setFilterStatus(e.target.value)}
                >
                  <MenuItem value="all">全部</MenuItem>
                  <MenuItem value="completed">已完成</MenuItem>
                  <MenuItem value="generating">生成中</MenuItem>
                  <MenuItem value="draft">草稿</MenuItem>
                  <MenuItem value="failed">失败</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <FormControl fullWidth>
                <InputLabel>排序</InputLabel>
                <Select
                  value={sortBy}
                  onChange={(e) => setSortBy(e.target.value)}
                >
                  <MenuItem value="updatedAt">更新时间</MenuItem>
                  <MenuItem value="createdAt">创建时间</MenuItem>
                  <MenuItem value="title">标题</MenuItem>
                  <MenuItem value="author">作者</MenuItem>
                  <MenuItem value="downloadCount">下载次数</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            <Grid item xs={12} md={2}>
              <Button
                fullWidth
                variant="outlined"
                startIcon={<SortIcon />}
                onClick={() => setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')}
              >
                {sortOrder === 'asc' ? '升序' : '降序'}
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      {/* 报告列表 */}
      {loading ? (
        <Box display="flex" justifyContent="center" py={4}>
          <CircularProgress />
        </Box>
      ) : filteredReports.length === 0 ? (
        <Card>
          <CardContent>
            <Box textAlign="center" py={4}>
              <ReportIcon sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                没有找到报告
              </Typography>
              <Typography variant="body2" color="text.secondary">
                尝试调整搜索条件或创建新报告
              </Typography>
            </Box>
          </CardContent>
        </Card>
      ) : (
        <Grid container spacing={3}>
          {filteredReports.map((report) => (
            <Grid item xs={12} sm={6} md={4} lg={3} key={report.id}>
              <ReportCard report={report} />
            </Grid>
          ))}
        </Grid>
      )}

      {/* 预览对话框 */}
      <Dialog
        open={previewDialog}
        onClose={() => setPreviewDialog(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box display="flex" alignItems="center">
            <ReportIcon sx={{ mr: 1 }} />
            {selectedReport?.title}
          </Box>
        </DialogTitle>
        <DialogContent>
          {selectedReport && (
            <Box>
              <Typography variant="body1" paragraph>
                {selectedReport.description}
              </Typography>
              <Divider sx={{ my: 2 }} />
              <Grid container spacing={2}>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    报告类型
                  </Typography>
                  <Typography>{getTypeText(selectedReport.type)}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    文件格式
                  </Typography>
                  <Typography>{selectedReport.format.toUpperCase()}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    文件大小
                  </Typography>
                  <Typography>{formatFileSize(selectedReport.size)}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    页数
                  </Typography>
                  <Typography>{selectedReport.pages || '未知'}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    作者
                  </Typography>
                  <Typography>{selectedReport.author.name}</Typography>
                </Grid>
                <Grid item xs={6}>
                  <Typography variant="subtitle2" color="text.secondary">
                    更新时间
                  </Typography>
                  <Typography>
                    {format(new Date(selectedReport.updatedAt), 'yyyy-MM-dd HH:mm', { locale: zhCN })}
                  </Typography>
                </Grid>
              </Grid>
              <Box mt={2}>
                <Typography variant="subtitle2" color="text.secondary" gutterBottom>
                  标签
                </Typography>
                <Box display="flex" flexWrap="wrap" gap={0.5}>
                  {selectedReport.tags.map((tag) => (
                    <Chip key={tag} label={tag} size="small" />
                  ))}
                </Box>
              </Box>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setPreviewDialog(false)}>
            关闭
          </Button>
          <Button
            variant="contained"
            startIcon={<DownloadIcon />}
            onClick={() => selectedReport && handleDownload(selectedReport)}
          >
            下载
          </Button>
        </DialogActions>
      </Dialog>

      {/* 右键菜单 */}
      <Menu
        open={contextMenu !== null}
        onClose={handleCloseContextMenu}
        anchorReference="anchorPosition"
        anchorPosition={
          contextMenu !== null
            ? { top: contextMenu.mouseY, left: contextMenu.mouseX }
            : undefined
        }
      >
        <MenuItem onClick={() => contextMenu && handleView(contextMenu.report)}>
          <ListItemIcon>
            <ViewIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>查看</ListItemText>
        </MenuItem>
        <MenuItem onClick={() => contextMenu && handleDownload(contextMenu.report)}>
          <ListItemIcon>
            <DownloadIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>下载</ListItemText>
        </MenuItem>
        <MenuItem onClick={() => contextMenu && handleShare(contextMenu.report)}>
          <ListItemIcon>
            <ShareIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>分享</ListItemText>
        </MenuItem>
        <MenuItem onClick={() => contextMenu && handleEdit(contextMenu.report)}>
          <ListItemIcon>
            <EditIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>编辑</ListItemText>
        </MenuItem>
        <Divider />
        <MenuItem onClick={() => contextMenu && handleStar(contextMenu.report)}>
          <ListItemIcon>
            {contextMenu?.report.isStarred ? <StarIcon fontSize="small" /> : <StarBorderIcon fontSize="small" />}
          </ListItemIcon>
          <ListItemText>{contextMenu?.report.isStarred ? '取消收藏' : '收藏'}</ListItemText>
        </MenuItem>
        <MenuItem onClick={() => contextMenu && handleBookmark(contextMenu.report)}>
          <ListItemIcon>
            {contextMenu?.report.isBookmarked ? <BookmarkIcon fontSize="small" /> : <BookmarkBorderIcon fontSize="small" />}
          </ListItemIcon>
          <ListItemText>{contextMenu?.report.isBookmarked ? '取消书签' : '添加书签'}</ListItemText>
        </MenuItem>
        <Divider />
        <MenuItem onClick={() => contextMenu && handleDelete(contextMenu.report)}>
          <ListItemIcon>
            <DeleteIcon fontSize="small" />
          </ListItemIcon>
          <ListItemText>删除</ListItemText>
        </MenuItem>
      </Menu>
    </Box>
  );
};

export default ReportViewer;
