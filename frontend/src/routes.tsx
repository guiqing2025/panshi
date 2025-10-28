import React, { lazy, Suspense } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { CircularProgress, Box } from '@mui/material';

// Components
import { Login } from './components/Login/Login';
import { AccessLogs } from './components/KnowledgeBase/AccessLogs';
import SimpleChatInterface from './components/SimpleChatInterface';
import AuditLogs from './components/AuditLogs/AuditLogs';
import TestKnowledgeBase from './components/TestKnowledgeBase';

// Lazy loaded components
const Dashboard = lazy(() => import('./components/Dashboard/Dashboard').then(m => ({ default: m.Dashboard || (() => <div>Dashboard</div>) })));
const BedrockDashboard = lazy(() => import('./pages/BedrockDashboard'));
const DocumentDashboard = lazy(() => import('./components/DocumentDashboard/DocumentDashboard').then(m => ({ default: m.default || (() => <div>Document Dashboard</div>) })));
const KnowledgeBase = lazy(() => import('./components/KnowledgeBase/KnowledgeBase').then(m => ({ default: m.KnowledgeBase || (() => <div>Knowledge Base</div>) })));
const Settings = lazy(() => import('./components/Settings/Settings').then(m => ({ default: m.Settings || (() => <div>Settings</div>) })));
const ComplianceMonitoringPage = lazy(() => import('./pages/ComplianceMonitoringPage'));
// Compliance Analysis Components
const SensitiveDataDetection = lazy(() => import('./components/ComplianceAnalysis/SensitiveDataDetection'));
const RiskAssessment = lazy(() => import('./components/ComplianceAnalysis/RiskAssessment'));
const ComplianceReport = lazy(() => import('./components/ComplianceAnalysis/ComplianceReport'));


// Report Generation Components
const ReportGenerator = lazy(() => import('./components/ComplianceReports/ReportGenerator'));
const ReportViewer = lazy(() => import('./components/ComplianceReports/ReportViewer'));
const ReportExport = lazy(() => import('./components/ComplianceReports/ReportExport'));

// Real-time Monitoring Components
const RealTimeMonitoring = lazy(() => import('./components/ComplianceMonitoring/RealTimeMonitoring'));
const RiskAlerts = lazy(() => import('./components/ComplianceMonitoring/RiskAlerts'));
const ComplianceDashboard = lazy(() => import('./components/ComplianceMonitoring/ComplianceDashboard'));

// Industry-specific Components
const HealthcareCompliance = lazy(() => import('./components/HealthcareCompliance/HealthcareCompliance'));
const FinancialCompliance = lazy(() => import('./components/FinancialCompliance/FinancialCompliance'));
const GeneralCompliance = lazy(() => import('./components/GeneralCompliance/GeneralCompliance'));

// Charts Components
const RiskDistributionChart = lazy(() => import('./components/Charts/RiskDistributionChart'));
const ComplianceTrendChart = lazy(() => import('./components/Charts/ComplianceTrendChart'));
const ViolationStatisticsChart = lazy(() => import('./components/Charts/ViolationStatisticsChart'));
const IndustryComparisonChart = lazy(() => import('./components/Charts/IndustryComparisonChart'));

// Loading component
const LoadingFallback = () => (
  <Box
    sx={{
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      height: '100vh',
    }}
  >
    <CircularProgress />
  </Box>
);

// Protected route wrapper
const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [isAuthenticated, setIsAuthenticated] = React.useState<boolean | null>(null);

  React.useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem('auth_token');
      if (!token) {
        setIsAuthenticated(false);
        return;
      }

      try {
        // 验证token是否有效
        const response = await fetch('http://localhost:8888/api/v1/auth/me', {
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        });

        if (response.ok) {
          setIsAuthenticated(true);
        } else {
          // Token无效，清除并重定向到登录页
          localStorage.removeItem('auth_token');
          setIsAuthenticated(false);
        }
      } catch (error) {
        console.error('Auth check failed:', error);
        localStorage.removeItem('auth_token');
        setIsAuthenticated(false);
      }
    };

    checkAuth();
  }, []);

  // 显示加载状态
  if (isAuthenticated === null) {
    return (
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'center',
          alignItems: 'center',
          height: '100vh',
        }}
      >
        <CircularProgress />
      </Box>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
};

const AppRoutes: React.FC = () => {
  return (
    <Suspense fallback={<LoadingFallback />}>
      <Routes>
        {/* Public routes */}
        <Route path="/login" element={<Login />} />

        {/* Protected routes */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Navigate to="/chat" replace />
            </ProtectedRoute>
          }
        />

        <Route
          path="/chat"
          element={
            <ProtectedRoute>
              <SimpleChatInterface />
            </ProtectedRoute>
          }
        />

        <Route
          path="/audit-logs"
          element={
            <ProtectedRoute>
              <AuditLogs />
            </ProtectedRoute>
          }
        />

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DocumentDashboard />
            </ProtectedRoute>
          }
        />


        <Route
          path="/knowledge-base"
          element={
            <ProtectedRoute>
              <KnowledgeBase />
            </ProtectedRoute>
          }
        />

        <Route
          path="/knowledge-base/access-logs"
          element={
            <ProtectedRoute>
              <AccessLogs />
            </ProtectedRoute>
          }
        />

        <Route
          path="/settings"
          element={
            <ProtectedRoute>
              <Settings />
            </ProtectedRoute>
          }
        />

        <Route
          path="/compliance-monitoring"
          element={
            <ProtectedRoute>
              <ComplianceMonitoringPage />
            </ProtectedRoute>
          }
        />

        {/* Compliance Analysis Routes */}

        <Route
          path="/sensitive-data-detection"
          element={
            <ProtectedRoute>
              <SensitiveDataDetection />
            </ProtectedRoute>
          }
        />

        <Route
          path="/risk-assessment"
          element={
            <ProtectedRoute>
              <RiskAssessment />
            </ProtectedRoute>
          }
        />

        <Route
          path="/compliance-report"
          element={
            <ProtectedRoute>
              <ComplianceReport />
            </ProtectedRoute>
          }
        />


        {/* Report Generation Routes */}
        <Route
          path="/report-generator"
          element={
            <ProtectedRoute>
              <ReportGenerator />
            </ProtectedRoute>
          }
        />

        <Route
          path="/report-viewer"
          element={
            <ProtectedRoute>
              <ReportViewer />
            </ProtectedRoute>
          }
        />

        <Route
          path="/report-export"
          element={
            <ProtectedRoute>
              <ReportExport />
            </ProtectedRoute>
          }
        />

        {/* Real-time Monitoring Routes */}
        <Route
          path="/real-time-monitoring"
          element={
            <ProtectedRoute>
              <RealTimeMonitoring />
            </ProtectedRoute>
          }
        />

        <Route
          path="/risk-alerts"
          element={
            <ProtectedRoute>
              <RiskAlerts />
            </ProtectedRoute>
          }
        />

        <Route
          path="/compliance-dashboard"
          element={
            <ProtectedRoute>
              <ComplianceDashboard />
            </ProtectedRoute>
          }
        />

        {/* Industry-specific Routes */}
        <Route
          path="/healthcare-compliance"
          element={
            <ProtectedRoute>
              <HealthcareCompliance />
            </ProtectedRoute>
          }
        />

        <Route
          path="/financial-compliance"
          element={
            <ProtectedRoute>
              <FinancialCompliance />
            </ProtectedRoute>
          }
        />

        <Route
          path="/general-compliance"
          element={
            <ProtectedRoute>
              <GeneralCompliance />
            </ProtectedRoute>
          }
        />

        {/* Charts Routes */}
        <Route
          path="/risk-distribution-chart"
          element={
            <ProtectedRoute>
              <RiskDistributionChart />
            </ProtectedRoute>
          }
        />

        <Route
          path="/compliance-trend-chart"
          element={
            <ProtectedRoute>
              <ComplianceTrendChart />
            </ProtectedRoute>
          }
        />

        <Route
          path="/violation-statistics-chart"
          element={
            <ProtectedRoute>
              <ViolationStatisticsChart />
            </ProtectedRoute>
          }
        />

        <Route
          path="/industry-comparison-chart"
          element={
            <ProtectedRoute>
              <IndustryComparisonChart />
            </ProtectedRoute>
          }
        />

        {/* Catch all - redirect to home */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
};

export default AppRoutes;