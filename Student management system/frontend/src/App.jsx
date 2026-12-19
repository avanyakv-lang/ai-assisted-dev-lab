import { BrowserRouter, Routes, Route } from 'react-router-dom'
import ProtectedRoute from './routes/ProtectedRoute.jsx'
import RoleRedirect from './routes/RoleRedirect.jsx'
import AppLayout from './components/layout/AppLayout.jsx'
import LoginPage from './pages/LoginPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import ChangePasswordPage from './pages/ChangePasswordPage.jsx'
import DashboardPage from './pages/admin/DashboardPage.jsx'
import StudentsListPage from './pages/admin/StudentsListPage.jsx'
import StudentFormPage from './pages/admin/StudentFormPage.jsx'
import StudentDetailPage from './pages/admin/StudentDetailPage.jsx'
import CoursesListPage from './pages/admin/CoursesListPage.jsx'
import CourseFormPage from './pages/admin/CourseFormPage.jsx'
import CourseDetailPage from './pages/admin/CourseDetailPage.jsx'
import AttendancePage from './pages/admin/AttendancePage.jsx'
import MarksPage from './pages/admin/MarksPage.jsx'
import MyProfilePage from './pages/student/MyProfilePage.jsx'
import MyCoursesPage from './pages/student/MyCoursesPage.jsx'
import MyAttendancePage from './pages/student/MyAttendancePage.jsx'
import MyMarksPage from './pages/student/MyMarksPage.jsx'

export default function App() {
  return <BrowserRouter><Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route element={<ProtectedRoute />}>
      <Route element={<AppLayout />}>
        <Route path="/change-password" element={<ChangePasswordPage />} />
        <Route element={<ProtectedRoute allowedRoles={['admin']} />}>
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/students" element={<StudentsListPage />} />
          <Route path="/students/new" element={<StudentFormPage />} />
          <Route path="/students/:id" element={<StudentDetailPage />} />
          <Route path="/students/:id/edit" element={<StudentFormPage />} />
          <Route path="/courses" element={<CoursesListPage />} />
          <Route path="/courses/new" element={<CourseFormPage />} />
          <Route path="/courses/:id" element={<CourseDetailPage />} />
          <Route path="/courses/:id/edit" element={<CourseFormPage />} />
          <Route path="/attendance" element={<AttendancePage />} />
          <Route path="/marks" element={<MarksPage />} />
        </Route>
        <Route element={<ProtectedRoute allowedRoles={['student']} />}>
          <Route path="/me" element={<MyProfilePage />} />
          <Route path="/me/courses" element={<MyCoursesPage />} />
          <Route path="/me/attendance" element={<MyAttendancePage />} />
          <Route path="/me/marks" element={<MyMarksPage />} />
        </Route>
      </Route>
    </Route>
    <Route path="/" element={<RoleRedirect />} />
    <Route path="*" element={<NotFoundPage />} />
  </Routes></BrowserRouter>
}
