import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { useAuth } from '../contexts/AuthContext';
import Layout from '../components/Layout';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { BookOpen, Save, Plus } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const TeacherGrades = () => {
  const { getAuthHeaders } = useAuth();
  const [subjects, setSubjects] = useState([]);
  const [selectedSubject, setSelectedSubject] = useState(null);
  const [students, setStudents] = useState([]);
  const [grades, setGrades] = useState({});
  const [assignmentName, setAssignmentName] = useState('');
  const [maxScore, setMaxScore] = useState(100);
  const [gradeDate, setGradeDate] = useState(new Date().toISOString().split('T')[0]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchTeacherData();
  }, []);

  const fetchTeacherData = async () => {
    try {
      const response = await axios.get(`${API}/teacher/dashboard`, {
        headers: getAuthHeaders()
      });
      setSubjects(response.data.subjects || []);
      if (response.data.subjects && response.data.subjects.length > 0) {
        setSelectedSubject(response.data.subjects[0]);
      }
    } catch (error) {
      toast.error('فشل تحميل البيانات');
    }
  };

  useEffect(() => {
    if (selectedSubject) {
      fetchStudents();
    }
  }, [selectedSubject]);

  const fetchStudents = async () => {
    try {
      const response = await axios.get(`${API}/teacher/students`, {
        headers: getAuthHeaders()
      });
      const subjectStudents = response.data.filter(s => 
        subjects.find(sub => sub.id === selectedSubject.id && sub.class_id === s.class_id)
      );
      setStudents(subjectStudents);
      
      const initialGrades = {};
      subjectStudents.forEach(student => {
        initialGrades[student.id] = '';
      });
      setGrades(initialGrades);
    } catch (error) {
      toast.error('فشل تحميل الطلاب');
    }
  };

  const handleGradeChange = (studentId, value) => {
    setGrades(prev => ({
      ...prev,
      [studentId]: value
    }));
  };

  const saveGrades = async () => {
    if (!assignmentName) {
      toast.error('الرجاء إدخال اسم الاختبار/الواجب');
      return;
    }

    setLoading(true);
    try {
      const promises = Object.entries(grades).map(([studentId, score]) => {
        if (score && score > 0) {
          return axios.post(`${API}/grades`, {
            student_id: studentId,
            subject_id: selectedSubject.id,
            assignment_name: assignmentName,
            score: parseFloat(score),
            max_score: parseFloat(maxScore),
            date: gradeDate
          }, {
            headers: getAuthHeaders()
          });
        }
        return Promise.resolve();
      });

      await Promise.all(promises);
      toast.success('تم حفظ الدرجات بنجاح');
      
      // Reset
      setAssignmentName('');
      const resetGrades = {};
      students.forEach(student => {
        resetGrades[student.id] = '';
      });
      setGrades(resetGrades);
    } catch (error) {
      toast.error('فشل حفظ الدرجات');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 mb-2">رصد الدرجات</h1>
          <p className="text-slate-600">أدخل درجات الطلاب للاختبارات والواجبات</p>
        </div>

        {/* Assignment Info */}
        <Card>
          <CardContent className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <div>
                <label className="block text-sm font-medium mb-2">المادة</label>
                <Select value={selectedSubject?.id} onValueChange={(value) => {
                  const subject = subjects.find(s => s.id === value);
                  setSelectedSubject(subject);
                }}>
                  <SelectTrigger data-testid="subject-select">
                    <SelectValue placeholder="اختر المادة" />
                  </SelectTrigger>
                  <SelectContent>
                    {subjects.map(subject => (
                      <SelectItem key={subject.id} value={subject.id}>{subject.name}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">اسم الاختبار/الواجب</label>
                <Input
                  data-testid="assignment-name-input"
                  value={assignmentName}
                  onChange={(e) => setAssignmentName(e.target.value)}
                  placeholder="مثال: اختبار الوحدة الأولى"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">الدرجة العظمى</label>
                <Input
                  data-testid="max-score-input"
                  type="number"
                  value={maxScore}
                  onChange={(e) => setMaxScore(e.target.value)}
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-2">التاريخ</label>
                <input
                  type="date"
                  data-testid="date-input"
                  value={gradeDate}
                  onChange={(e) => setGradeDate(e.target.value)}
                  className="w-full px-3 py-2 border border-slate-300 rounded-md"
                />
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Students Grades */}
        {students.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BookOpen size={24} />
                قائمة الطلاب ({students.length})
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {students.map((student) => (
                  <div
                    key={student.id}
                    data-testid={`student-grade-${student.full_name}`}
                    className="flex items-center justify-between p-4 bg-slate-50 rounded-lg"
                  >
                    <div className="flex-1">
                      <p className="font-semibold text-slate-900">{student.full_name}</p>
                      <p className="text-sm text-slate-600">المعدل الحالي: {student.average_grade}%</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <Input
                        data-testid={`grade-input-${student.full_name}`}
                        type="number"
                        min="0"
                        max={maxScore}
                        value={grades[student.id]}
                        onChange={(e) => handleGradeChange(student.id, e.target.value)}
                        placeholder="الدرجة"
                        className="w-24"
                      />
                      <span className="text-slate-600">/ {maxScore}</span>
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-6 flex justify-end">
                <Button
                  data-testid="save-grades-button"
                  onClick={saveGrades}
                  disabled={loading}
                  className="bg-indigo-700 hover:bg-indigo-800 flex items-center gap-2"
                >
                  <Save size={20} />
                  {loading ? 'جاري الحفظ...' : 'حفظ الدرجات'}
                </Button>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </Layout>
  );
};

export default TeacherGrades;
