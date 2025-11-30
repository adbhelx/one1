import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Home, User, BookOpen, Settings, LogOut, Menu, X, Bell } from 'lucide-react';
import { Button } from './ui/button';

const Layout = ({ children }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const getNavigationItems = () => {
    const baseItems = [
      { icon: Home, label: 'الرئيسية', path: '/dashboard' },
    ];

    if (user?.role === 'parent') {
      return [
        ...baseItems,
        { icon: User, label: 'أبنائي', path: '/children' },
        { icon: Bell, label: 'الإشعارات', path: '/notifications' },
      ];
    } else if (user?.role === 'teacher') {
      return [
        ...baseItems,
        { icon: BookOpen, label: 'فصولي', path: '/classes' },
        { icon: User, label: 'الطلاب', path: '/students' },
        { icon: Bell, label: 'الإشعارات', path: '/notifications' },
      ];
    } else if (user?.role === 'admin') {
      return [
        ...baseItems,
        { icon: User, label: 'الطلاب', path: '/students' },
        { icon: BookOpen, label: 'الفصول', path: '/classes' },
        { icon: Settings, label: 'الإعدادات', path: '/settings' },
      ];
    } else if (user?.role === 'student') {
      return [
        ...baseItems,
        { icon: BookOpen, label: 'واجباتي', path: '/assignments' },
        { icon: User, label: 'درجاتي', path: '/grades' },
        { icon: Bell, label: 'الإشعارات', path: '/notifications' },
      ];
    }
    return baseItems;
  };

  const navItems = getNavigationItems();

  return (
    <div className="min-h-screen bg-slate-50" dir="rtl">
      {/* Mobile Header */}
      <div className="lg:hidden fixed top-0 left-0 right-0 bg-white border-b border-slate-200 z-50">
        <div className="flex items-center justify-between p-4">
          <button
            data-testid="mobile-menu-button"
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 hover:bg-slate-100 rounded-lg transition-colors"
          >
            {sidebarOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
          <h1 className="text-xl font-bold text-indigo-700">المدرسة</h1>
          <div className="w-10" />
        </div>
      </div>

      {/* Sidebar - Desktop */}
      <aside className="hidden lg:block fixed top-0 right-0 h-screen w-64 bg-white border-l border-slate-200 shadow-sm z-40">
        <div className="p-6">
          <h1 className="text-2xl font-bold text-indigo-700 mb-2">المدرسة</h1>
          <p className="text-sm text-slate-500">{user?.full_name}</p>
          <p className="text-xs text-slate-400">{user?.role === 'parent' ? 'ولي أمر' : user?.role === 'teacher' ? 'معلم' : user?.role === 'admin' ? 'مدير' : 'طالب'}</p>
        </div>
        
        <nav className="px-3 space-y-1">
          {navItems.map((item) => (
            <button
              key={item.path}
              data-testid={`nav-${item.label}`}
              onClick={() => navigate(item.path)}
              className="w-full flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-100 transition-colors text-right"
            >
              <item.icon size={20} className="text-slate-600" />
              <span className="text-slate-700 font-medium">{item.label}</span>
            </button>
          ))}
          
          <button
            data-testid="logout-button"
            onClick={handleLogout}
            className="w-full flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-red-50 text-red-600 transition-colors text-right mt-4"
          >
            <LogOut size={20} />
            <span className="font-medium">تسجيل الخروج</span>
          </button>
        </nav>
      </aside>

      {/* Sidebar - Mobile */}
      {sidebarOpen && (
        <div className="lg:hidden fixed inset-0 z-40">
          <div className="absolute inset-0 bg-black/50" onClick={() => setSidebarOpen(false)} />
          <aside className="absolute top-0 right-0 h-screen w-64 bg-white shadow-lg">
            <div className="p-6">
              <h1 className="text-2xl font-bold text-indigo-700 mb-2">المدرسة</h1>
              <p className="text-sm text-slate-500">{user?.full_name}</p>
              <p className="text-xs text-slate-400">{user?.role === 'parent' ? 'ولي أمر' : user?.role === 'teacher' ? 'معلم' : user?.role === 'admin' ? 'مدير' : 'طالب'}</p>
            </div>
            
            <nav className="px-3 space-y-1">
              {navItems.map((item) => (
                <button
                  key={item.path}
                  data-testid={`nav-mobile-${item.label}`}
                  onClick={() => {
                    navigate(item.path);
                    setSidebarOpen(false);
                  }}
                  className="w-full flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-slate-100 transition-colors text-right"
                >
                  <item.icon size={20} className="text-slate-600" />
                  <span className="text-slate-700 font-medium">{item.label}</span>
                </button>
              ))}
              
              <button
                data-testid="logout-button-mobile"
                onClick={handleLogout}
                className="w-full flex items-center gap-3 px-4 py-3 rounded-lg hover:bg-red-50 text-red-600 transition-colors text-right mt-4"
              >
                <LogOut size={20} />
                <span className="font-medium">تسجيل الخروج</span>
              </button>
            </nav>
          </aside>
        </div>
      )}

      {/* Main Content */}
      <main className="lg:mr-64 min-h-screen pt-20 lg:pt-0">
        <div className="p-4 md:p-8">
          {children}
        </div>
      </main>

      {/* Bottom Navigation - Mobile */}
      <div className="lg:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-slate-200 shadow-lg z-50">
        <div className="flex justify-around items-center py-2">
          {navItems.slice(0, 4).map((item) => (
            <button
              key={item.path}
              data-testid={`bottom-nav-${item.label}`}
              onClick={() => navigate(item.path)}
              className="flex flex-col items-center gap-1 p-2 hover:bg-slate-50 rounded-lg transition-colors"
            >
              <item.icon size={20} className="text-slate-600" />
              <span className="text-xs text-slate-600">{item.label}</span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Layout;