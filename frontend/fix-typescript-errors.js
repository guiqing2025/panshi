#!/usr/bin/env node

const fs = require('fs');
const path = require('path');

// 需要修复的文件列表
const filesToFix = [
  'src/components/Charts/ComplianceTrendChart.tsx',
  'src/components/Charts/IndustryComparisonChart.tsx',
  'src/components/Charts/RiskDistributionChart.tsx',
  'src/components/Charts/ViolationStatisticsChart.tsx',
  'src/components/ComplianceAnalysis/ComplianceAnalysis.tsx',
  'src/components/ComplianceAnalysis/ComplianceReport.tsx',
  'src/components/ComplianceAnalysis/ComplianceReportGenerator.tsx',
  'src/components/ComplianceAnalysis/DetailedComplianceReporter.tsx',
  'src/components/ComplianceAnalysis/RiskAssessment.tsx',
  'src/components/ComplianceAnalysis/SensitiveDataDetection.tsx',
  'src/components/ComplianceMonitoring/ComplianceDashboard.tsx',
  'src/components/ComplianceMonitoring/RealTimeMonitor.tsx',
  'src/components/ComplianceMonitoring/RealTimeMonitoring.tsx',
  'src/components/ComplianceMonitoring/RiskAlerts.tsx',
  'src/components/ComplianceReports/ReportExport.tsx',
  'src/components/ComplianceReports/ReportGenerator.tsx',
  'src/components/ComplianceReports/ReportViewer.tsx',
  'src/components/Dashboard/Dashboard.tsx',
  'src/components/DocumentDashboard/DocumentDashboard.tsx',
  'src/components/DocumentPreview/DocumentPreview.tsx',
  'src/components/DocumentPreview/FullDocumentPreview.tsx',
  'src/components/DocumentPreview/PDFPreview.tsx',
  'src/components/DocumentPreview/SimpleDocumentPreview.tsx',
  'src/components/DocumentUpload/DocumentUpload.tsx',
  'src/components/DocumentUpload/DropZone.tsx',
  'src/components/DocumentUpload/FileList.tsx',
  'src/components/DocumentUpload/FileValidator.ts',
  'src/components/DocumentUpload/UploadProgress.tsx',
  'src/components/DocumentUpload/hooks/useFileUpload.ts',
  'src/components/EnhancedComplianceAnalysis/EnhancedComplianceAnalysis.tsx',
  'src/components/FileUpload/FileUploadDialog.tsx',
  'src/components/FinancialCompliance/FinancialCompliance.tsx',
  'src/components/GeneralCompliance/GeneralCompliance.tsx',
  'src/components/HealthcareCompliance/HealthcareCompliance.tsx',
  'src/components/KnowledgeBase/AccessLogs.tsx',
  'src/components/KnowledgeBase/KnowledgeBase.tsx',
  'src/components/Settings/Settings.tsx',
  'src/components/SimpleChatInterface.tsx',
  'src/components/TaskTracker/TaskProgressDashboard.tsx',
  'src/contexts/AuthContext.tsx',
  'src/contexts/WebSocketContext.tsx',
  'src/layouts/MainLayout.tsx',
  'src/optimizations/LazyLoader.tsx',
  'src/optimizations/StateManager.tsx',
  'src/pages/BedrockDashboard.tsx',
  'src/routes.tsx',
  'src/services/documentsService.ts',
  'src/services/hooks/useWebSocket.ts',
  'src/store/index.ts',
  'src/store/middleware/apiMiddleware.ts',
  'src/store/slices/authSlice.ts',
  'src/store/slices/documentsSlice.ts',
  'src/store/slices/knowledgeSlice.ts',
  'src/store/slices/settingsSlice.ts',
  'src/test/integration/api.test.ts',
  'src/theme/index.ts',
  'src/theme/typography.ts'
];

// 需要移除的未使用导入模式
const unusedImports = [
  'useEffect',
  'useState',
  'useCallback',
  'useMemo',
  'useRef',
  'useContext',
  'useReducer',
  'useDispatch',
  'useSelector',
  'Paper',
  'Divider',
  'Tooltip',
  'Alert',
  'Badge',
  'Avatar',
  'List',
  'ListItem',
  'ListItemText',
  'ListItemIcon',
  'TextField',
  'FormControl',
  'InputLabel',
  'Select',
  'MenuItem',
  'Accordion',
  'AccordionSummary',
  'AccordionDetails',
  'Stepper',
  'Step',
  'StepLabel',
  'StepContent',
  'Snackbar',
  'Button',
  'Chip',
  'Grid',
  'LinearProgress',
  'TableHead',
  'AlertTitle',
  'IconButton',
  'FormControlLabel',
  'Switch',
  'Security',
  'Rule',
  'Download',
  'FilterList',
  'Edit',
  'Delete',
  'TrendingUp',
  'TrendingDown',
  'TrendingFlat',
  'ExpandMore',
  'Share',
  'Print',
  'Email',
  'Gavel',
  'Schedule',
  'Assessment',
  'CheckCircle',
  'Error',
  'Info',
  'Warning',
  'Visibility',
  'Description',
  'Business',
  'HealthAndSafety',
  'Privacy',
  'Settings',
  'VisibilityOff',
  'Lock',
  'Shield',
  'CreditCard',
  'FilterIcon',
  'SearchIcon',
  'SortIcon',
  'MoreIcon',
  'CloseIcon',
  'ExpandMoreIcon',
  'PersonIcon',
  'ScheduleIcon',
  'AssignmentIcon',
  'PriorityHighIcon',
  'FlagIcon',
  'VisibilityIcon',
  'EditIcon',
  'DeleteIcon',
  'ArchiveIcon',
  'RestoreIcon',
  'RefreshIcon',
  'ShareIcon',
  'PrintIcon',
  'SecurityIcon',
  'ShieldIcon',
  'BugReportIcon',
  'NotificationsIcon',
  'NotificationsOffIcon',
  'BarChartIcon',
  'PieChartIcon',
  'TimelineIcon',
  'Compare',
  'TaskIcon',
  'axios',
  'getApiUrl',
  'io',
  'formatFileSize',
  'beforeAll',
  'theme',
  't',
  'event',
  'name',
  'documentId',
  'userId',
  'reportFormat',
  'onDataUpdate',
  'setLoading',
  'setSelectedData',
  'getStatusColor',
  'getSeverityColor',
  'getRiskColor',
  'getSeverityIcon',
  'loading',
  'retryCount',
  'retryDelay',
  'state',
  'instance',
  'onProgress',
  'index',
  'resetWebSocketService',
  'setSocket',
  'Dashboard',
  'BedrockDashboard'
];

function removeUnusedImports(filePath) {
  try {
    let content = fs.readFileSync(filePath, 'utf8');
    let modified = false;
    
    // 移除未使用的导入
    unusedImports.forEach(importName => {
      // 匹配导入语句
      const importRegex = new RegExp(`import\\s*{[^}]*\\b${importName}\\b[^}]*}\\s*from\\s*['"][^'"]+['"];?\\s*`, 'g');
      const singleImportRegex = new RegExp(`import\\s*{\\s*${importName}\\s*}\\s*from\\s*['"][^'"]+['"];?\\s*`, 'g');
      
      if (content.match(importRegex)) {
        content = content.replace(importRegex, '');
        modified = true;
      }
      
      if (content.match(singleImportRegex)) {
        content = content.replace(singleImportRegex, '');
        modified = true;
      }
    });
    
    // 清理多余的空行
    content = content.replace(/\n\s*\n\s*\n/g, '\n\n');
    
    if (modified) {
      fs.writeFileSync(filePath, content);
      console.log(`Fixed unused imports in ${filePath}`);
    }
  } catch (error) {
    console.error(`Error processing ${filePath}:`, error.message);
  }
}

// 执行修复
console.log('Starting TypeScript error fixes...');

filesToFix.forEach(filePath => {
  const fullPath = path.join(__dirname, filePath);
  if (fs.existsSync(fullPath)) {
    removeUnusedImports(fullPath);
  } else {
    console.log(`File not found: ${fullPath}`);
  }
});

console.log('TypeScript error fixes completed!');
