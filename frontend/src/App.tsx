import { zodResolver } from "@hookform/resolvers/zod";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, BookOpen, Bot, CheckCircle2, Heart, Leaf, LogOut, Plus, Search, Shield, Trash2 } from "lucide-react";
import { createContext, useContext, useMemo, useState } from "react";
import type { FormEvent, ReactNode } from "react";
import { useForm } from "react-hook-form";
import { Link, Navigate, Route, Routes, useNavigate, useParams } from "react-router-dom";
import { z } from "zod";
import { AdminReport, api, clearToken, getToken, Quiz, setToken, User } from "./lib/api";

type AuthContextValue = {
  user?: User;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, name: string, password: string) => Promise<void>;
  logout: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

const difficultyLabel = (value: string) => ({ easy: "쉬움", medium: "보통", hard: "어려움" })[value] ?? value;
const categoryLabel = (value: string) => ({ Science: "과학", General: "일반" })[value] ?? value;
const quizStatusOptions = ["published", "archived"];
const reportStatusOptions = ["open", "reviewing", "resolved", "dismissed"];
const quizStatusLabel = (value: string) => ({ published: "공개", archived: "비공개" })[value] ?? value;
const reportStatusLabel = (value: string) => ({ open: "접수", reviewing: "검토 중", resolved: "처리 완료", dismissed: "기각" })[value] ?? value;
const errorMessage = (error: unknown) => {
  const message = error instanceof Error ? error.message : "요청을 처리하지 못했습니다.";
  if (message.includes("OPENAI_API_KEY")) return "AI 기능을 사용하려면 OPENAI_API_KEY 설정이 필요합니다.";
  if (message.includes("Invalid email or password")) return "이메일 또는 비밀번호가 올바르지 않습니다.";
  if (message.includes("Email already registered")) return "이미 가입된 이메일입니다.";
  return message;
};

function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error("Auth context missing");
  return value;
}

function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();
  const [token, setTokenState] = useState(getToken());
  const { data: user, isLoading } = useQuery({
    queryKey: ["me", token],
    queryFn: () => api<User>("/auth/me"),
    enabled: Boolean(token),
    retry: false,
  });

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isLoading,
      login: async (email, password) => {
        const token = await api<{ access_token: string }>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) });
        setToken(token.access_token);
        setTokenState(token.access_token);
        await queryClient.invalidateQueries();
      },
      register: async (email, name, password) => {
        const token = await api<{ access_token: string }>("/auth/register", { method: "POST", body: JSON.stringify({ email, name, password }) });
        setToken(token.access_token);
        setTokenState(token.access_token);
        await queryClient.invalidateQueries();
      },
      logout: () => {
        clearToken();
        setTokenState("");
        queryClient.clear();
      },
    }),
    [isLoading, queryClient, user],
  );
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

function Shell() {
  const { user, logout } = useAuth();
  return (
    <div className="min-h-screen bg-[#f8fbf8]">
      <header className="sticky top-0 z-20 border-b border-emerald-100 bg-white/90 backdrop-blur">
        <nav className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
          <Link to="/" className="flex items-center gap-2 text-base font-bold text-canopy">
            <Leaf size={22} />
            Jungle Quiz
          </Link>
          <div className="flex flex-wrap items-center justify-end gap-2">
            <NavLink to="/ai" icon={<Bot size={16} />} label="AI 스튜디오" />
            <NavLink to="/my-quizzes" icon={<BookOpen size={16} />} label="내 퀴즈" />
            <NavLink to="/favorites" icon={<Heart size={16} />} label="즐겨찾기" />
            {user?.role === "admin" && <NavLink to="/admin" icon={<Shield size={16} />} label="관리자" />}
            {user ? (
              <button className="btn btn-secondary" onClick={logout} title="로그아웃">
                <LogOut size={16} />
              </button>
            ) : (
              <Link className="btn btn-primary" to="/login">
                로그인
              </Link>
            )}
          </div>
        </nav>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/login" element={<AuthPage mode="login" />} />
          <Route path="/register" element={<AuthPage mode="register" />} />
          <Route path="/quizzes/:id" element={<QuizDetail />} />
          <Route path="/quizzes/:id/solve" element={<SolveQuiz />} />
          <Route path="/attempts/:id" element={<ResultPage />} />
          <Route path="/quizzes/new" element={<Protected><QuizForm /></Protected>} />
          <Route path="/quizzes/:id/edit" element={<Protected><QuizForm /></Protected>} />
          <Route path="/my-quizzes" element={<Protected><QuizList title="내 퀴즈" path="/users/me/quizzes" /></Protected>} />
          <Route path="/favorites" element={<Protected><QuizList title="즐겨찾기" path="/favorites" /></Protected>} />
          <Route path="/profile" element={<Protected><Profile /></Protected>} />
          <Route path="/ai" element={<Protected><AIStudio /></Protected>} />
          <Route path="/admin" element={<AdminOnly><AdminDashboard /></AdminOnly>} />
        </Routes>
      </main>
    </div>
  );
}

function NavLink({ to, icon, label }: { to: string; icon: ReactNode; label: string }) {
  return (
    <Link className="btn btn-secondary hidden sm:inline-flex" to={to}>
      {icon}
      {label}
    </Link>
  );
}

function Protected({ children }: { children: ReactNode }) {
  return getToken() ? children : <Navigate to="/login" replace />;
}

function AdminOnly({ children }: { children: ReactNode }) {
  const { isLoading, user } = useAuth();
  if (!getToken()) return <Navigate to="/login" replace />;
  if (isLoading) return <p>관리자 권한을 확인하는 중...</p>;
  return user?.role === "admin" ? children : <Navigate to="/" replace />;
}

function Home() {
  const [q, setQ] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const { data = [], isLoading } = useQuery({ queryKey: ["quizzes", q, difficulty], queryFn: () => api<Quiz[]>(`/quizzes?q=${q}&difficulty=${difficulty}`) });
  return (
    <div className="space-y-8">
      <section className="grid items-end gap-6 border-b border-emerald-100 pb-8 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="max-w-3xl space-y-5">
          <p className="text-sm font-semibold uppercase tracking-wide text-leaf">프리미엄 정글 학습</p>
          <h1 className="max-w-2xl text-4xl font-bold leading-tight text-bark md:text-5xl">스마트 퀴즈 게시판</h1>
          
          <div className="flex flex-wrap gap-3">
            <Link to="/quizzes/new" className="btn btn-primary"><Plus size={18} />퀴즈 만들기</Link>
            <Link to="/ai" className="btn btn-secondary"><Bot size={18} />AI로 생성하기</Link>
          </div>
        </div>
        <div className="grid grid-cols-3 gap-3">
          {["https://images.unsplash.com/photo-1518531933037-91b2f5f229cc?auto=format&fit=crop&w=400&q=80", "https://images.unsplash.com/photo-1501004318641-b39e6451bec6?auto=format&fit=crop&w=400&q=80", "https://images.unsplash.com/photo-1533038590840-1cde6e668a91?auto=format&fit=crop&w=400&q=80"].map((src) => (
            <img key={src} src={src} className="aspect-[3/4] rounded-lg object-cover shadow-soft" />
          ))}
        </div>
      </section>
      <section className="flex flex-col gap-3 md:flex-row">
        <label className="relative flex-1">
          <Search className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
          <input className="field field-with-icon h-11" value={q} onChange={(event) => setQ(event.target.value)} placeholder="퀴즈 검색" />
        </label>
        <select className="field h-11 md:max-w-48" value={difficulty} onChange={(event) => setDifficulty(event.target.value)}>
          <option value="">전체 난이도</option>
          <option value="easy">쉬움</option>
          <option value="medium">보통</option>
          <option value="hard">어려움</option>
        </select>
      </section>
      {isLoading ? <p>퀴즈를 불러오는 중...</p> : <QuizGrid quizzes={data} />}
    </div>
  );
}

const authSchema = z.object({ email: z.string().email(), name: z.string().optional(), password: z.string().min(6) });

function AuthPage({ mode }: { mode: "login" | "register" }) {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const form = useForm<z.infer<typeof authSchema>>({ resolver: zodResolver(authSchema) });
  const [error, setError] = useState("");
  async function onSubmit(values: z.infer<typeof authSchema>) {
    try {
      if (mode === "login") await login(values.email, values.password);
      else await register(values.email, values.name || "정글 멤버", values.password);
      navigate("/");
    } catch (err) {
      setError(errorMessage(err));
    }
  }
  return (
    <section className="mx-auto max-w-md panel p-6">
      <h1 className="mb-4 text-2xl font-bold">{mode === "login" ? "로그인" : "회원가입"}</h1>
      <form className="space-y-3" onSubmit={form.handleSubmit(onSubmit)}>
        {mode === "register" && <input className="field" placeholder="이름" {...form.register("name")} />}
        <input className="field" placeholder="이메일" {...form.register("email")} />
        <input className="field" placeholder="비밀번호" type="password" {...form.register("password")} />
        {error && <p className="text-sm text-red-600">{error}</p>}
        <button className="btn btn-primary w-full" type="submit">{mode === "login" ? "로그인" : "가입하기"}</button>
        <Link className="block text-center text-sm text-canopy" to={mode === "login" ? "/register" : "/login"}>
          {mode === "login" ? "새 계정 만들기" : "이미 계정이 있어요"}
        </Link>
      </form>
    </section>
  );
}

function QuizGrid({ quizzes }: { quizzes: Quiz[] }) {
  if (!quizzes.length) return <p className="rounded-lg bg-mist p-4 text-slate-600">표시할 퀴즈가 없습니다.</p>;
  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      {quizzes.map((quiz) => <QuizCard key={quiz.id} quiz={quiz} />)}
    </div>
  );
}

function QuizCard({ quiz }: { quiz: Quiz }) {
  return (
    <Link to={`/quizzes/${quiz.id}`} className="panel grid grid-cols-[96px_1fr] gap-4 p-4 transition hover:-translate-y-0.5 hover:border-emerald-200">
      <img src={quiz.author.profile_image} className="h-24 w-24 rounded-lg object-cover" />
      <div className="min-w-0">
        <div className="mb-2 flex flex-wrap gap-2 text-xs font-semibold text-leaf">
          <span>{categoryLabel(quiz.category)}</span>
          <span>{difficultyLabel(quiz.difficulty)}</span>
          {quiz.is_ai_generated && <span>AI 검수됨</span>}
        </div>
        <h2 className="line-clamp-2 text-lg font-bold text-bark">{quiz.title}</h2>
        <p className="mt-1 line-clamp-2 text-sm text-slate-600">{quiz.description}</p>
        <p className="mt-3 text-xs text-slate-500">{quiz.times_taken}회 풀이 · 평균 {quiz.average_score}%</p>
      </div>
    </Link>
  );
}

function QuizList({ title, path }: { title: string; path: string }) {
  const { data = [] } = useQuery({ queryKey: [path], queryFn: () => api<Quiz[]>(path) });
  return <section className="space-y-4"><h1 className="text-2xl font-bold">{title}</h1><QuizGrid quizzes={data} /></section>;
}

function QuizDetail() {
  const { id } = useParams();
  const queryClient = useQueryClient();
  const [reportReason, setReportReason] = useState("");
  const [showReportForm, setShowReportForm] = useState(false);
  const [reportSubmitted, setReportSubmitted] = useState(false);
  const { data: quiz } = useQuery({ queryKey: ["quiz", id], queryFn: () => api<Quiz>(`/quizzes/${id}`) });
  const { data: favoriteQuizzes = [] } = useQuery({
    queryKey: ["/favorites"],
    queryFn: () => api<Quiz[]>("/favorites"),
    enabled: Boolean(getToken()),
  });
  const isFavorited = favoriteQuizzes.some((favoriteQuiz) => favoriteQuiz.id === Number(id));
  const favorite = useMutation({
    mutationFn: () => api<{ ok: boolean }>(`/favorites/${id}`, { method: isFavorited ? "DELETE" : "POST" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["/favorites"] }),
  });
  const report = useMutation({
    mutationFn: () => api<{ ok: boolean }>(`/quizzes/${id}/report`, { method: "POST", body: JSON.stringify({ reason: reportReason }) }),
    onSuccess: () => {
      setReportReason("");
      setShowReportForm(false);
      setReportSubmitted(true);
      queryClient.invalidateQueries({ queryKey: ["admin-reports"] });
    },
  });
  if (!quiz) return <p>퀴즈를 불러오는 중...</p>;
  return (
    <section className="grid gap-6 lg:grid-cols-[1fr_320px]">
      <div className="space-y-5">
        <div>
          <p className="text-sm font-semibold text-leaf">{categoryLabel(quiz.category)} · {difficultyLabel(quiz.difficulty)}</p>
          <h1 className="mt-2 text-4xl font-bold text-bark">{quiz.title}</h1>
          <p className="mt-3 text-slate-600">{quiz.description}</p>
        </div>
        {quiz.questions.map((question, index) => (
          <div className="panel p-4" key={question.id}>
            <p className="text-sm font-semibold text-slate-500">문제 {index + 1}</p>
            <h2 className="mt-1 font-semibold">{question.prompt}</h2>
          </div>
        ))}
      </div>
      <aside className="space-y-3">
        <img src={quiz.author.profile_image} className="aspect-square w-full rounded-lg object-cover shadow-soft" />
        <div className="panel p-4">
          <p className="font-semibold">{quiz.author.name}</p>
          <p className="text-sm text-slate-500">{quiz.times_taken}회 풀이 · 평균 {quiz.average_score}%</p>
          <div className="mt-4 grid gap-2">
            <Link className="btn btn-primary" to={`/quizzes/${quiz.id}/solve`}><CheckCircle2 size={18} />퀴즈 풀기</Link>
            {getToken() ? (
              <button
                className={`btn ${isFavorited ? "border border-rose-200 bg-rose-50 text-rose-600 hover:bg-rose-100" : "btn-secondary"}`}
                onClick={() => favorite.mutate()}
                aria-pressed={isFavorited}
                disabled={favorite.isPending}
              >
                <Heart size={18} className={isFavorited ? "fill-current" : ""} />
                {isFavorited ? "즐겨찾기 해제" : "즐겨찾기 저장"}
              </button>
            ) : (
              <Link className="btn btn-secondary" to="/login"><Heart size={18} />로그인 후 저장</Link>
            )}
            {getToken() ? (
              showReportForm ? (
                <form
                  className="grid gap-2"
                  onSubmit={(event) => {
                    event.preventDefault();
                    report.mutate();
                  }}
                >
                  <textarea
                    className="field min-h-24"
                    value={reportReason}
                    onChange={(event) => setReportReason(event.target.value)}
                    placeholder="이 퀴즈의 문제점을 입력하세요"
                    required
                    minLength={3}
                  />
                  {report.error && <p className="text-sm text-red-600">{errorMessage(report.error)}</p>}
                  <div className="grid grid-cols-2 gap-2">
                    <button className="btn btn-secondary" type="button" onClick={() => setShowReportForm(false)}>취소</button>
                    <button className="btn btn-primary" type="submit" disabled={report.isPending || reportReason.trim().length < 3}>신고 제출</button>
                  </div>
                </form>
              ) : (
                <>
                  {reportSubmitted && <p className="rounded-md bg-mist px-3 py-2 text-sm text-canopy">신고가 접수되었습니다.</p>}
                  <button className="btn btn-secondary" onClick={() => { setReportSubmitted(false); setShowReportForm(true); }}>
                    <AlertTriangle size={18} />
                    퀴즈 신고
                  </button>
                </>
              )
            ) : (
              <Link className="btn btn-secondary" to="/login"><AlertTriangle size={18} />로그인 후 신고</Link>
            )}
          </div>
        </div>
      </aside>
    </section>
  );
}

function SolveQuiz() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { data: quiz } = useQuery({ queryKey: ["solve", id], queryFn: () => api<Quiz>(`/quizzes/${id}/solve`) });
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const submit = useMutation({
    mutationFn: () => api<{ id: number }>(`/quizzes/${id}/submit`, { method: "POST", body: JSON.stringify({ answers: Object.entries(answers).map(([question_id, answer]) => ({ question_id: Number(question_id), answer })) }) }),
    onSuccess: (result) => navigate(`/attempts/${result.id}`),
  });
  if (!quiz) return <p>퀴즈를 불러오는 중...</p>;
  return (
    <section className="space-y-5">
      <h1 className="text-3xl font-bold">{quiz.title}</h1>
      {quiz.questions.map((question, index) => (
        <div className="panel p-4" key={question.id}>
          <p className="text-sm text-slate-500">문제 {index + 1} / {quiz.questions.length}</p>
          <h2 className="mt-1 font-semibold">{question.prompt}</h2>
          <div className="mt-3 grid gap-2">
            {question.options.map((option) => (
              <label className="flex cursor-pointer items-center gap-2 rounded-md border border-emerald-100 bg-white p-3" key={option.id}>
                <input type="radio" name={`q-${question.id}`} onChange={() => setAnswers({ ...answers, [question.id]: option.text })} />
                {option.text}
              </label>
            ))}
          </div>
        </div>
      ))}
      <button className="btn btn-primary" onClick={() => submit.mutate()}>답안 제출</button>
    </section>
  );
}

function ResultPage() {
  const { id } = useParams();
  const { data } = useQuery({ queryKey: ["attempt", id], queryFn: () => api<{ score: number; answers: { is_correct: boolean; feedback: string }[] }>(`/attempts/${id}/result`) });
  const tutor = useMutation({ mutationFn: () => api<{ summary: string; next_steps: string[] }>("/ai/tutor/explain", { method: "POST", body: JSON.stringify({ quiz_id: 0, attempt_id: Number(id) }) }) });
  if (!data) return <p>결과를 불러오는 중...</p>;
  return (
    <section className="space-y-4">
      <h1 className="text-3xl font-bold">결과</h1>
      <div className="panel p-5 text-2xl font-bold text-canopy">{data.score}%</div>
      {data.answers.map((answer, index) => <div className="panel p-4" key={index}><p>{answer.is_correct ? "정답" : "복습 필요"}</p><p className="text-sm text-slate-600">{answer.feedback}</p></div>)}
      <button className="btn btn-secondary" onClick={() => tutor.mutate()}><Bot size={18} />AI 튜터에게 묻기</button>
      {tutor.error && <p className="text-sm text-red-600">{errorMessage(tutor.error)}</p>}
      {tutor.data && <div className="panel p-4"><p>{tutor.data.summary}</p></div>}
    </section>
  );
}

const quizSchema = z.object({ title: z.string().min(3), description: z.string(), category: z.string(), difficulty: z.string(), prompt: z.string(), correct_answer: z.string() });

function QuizForm() {
  const navigate = useNavigate();
  const form = useForm<z.infer<typeof quizSchema>>({ resolver: zodResolver(quizSchema), defaultValues: { category: "Science", difficulty: "easy", description: "" } });
  const create = useMutation({
    mutationFn: (values: z.infer<typeof quizSchema>) => api<Quiz>("/quizzes", { method: "POST", body: JSON.stringify({ ...values, questions: [{ prompt: values.prompt, correct_answer: values.correct_answer, explanation: "핵심 개념을 다시 확인해 보세요.", options: [{ text: values.correct_answer, is_correct: true }, { text: "정답이 아닙니다", is_correct: false }] }] }) }),
    onSuccess: (quiz) => navigate(`/quizzes/${quiz.id}`),
  });
  return (
    <section className="mx-auto max-w-2xl space-y-4">
      <h1 className="text-3xl font-bold">퀴즈 만들기</h1>
      <form className="grid gap-3" onSubmit={form.handleSubmit((values) => create.mutate(values))}>
        <input className="field" placeholder="제목" {...form.register("title")} />
        <textarea className="field min-h-24" placeholder="설명" {...form.register("description")} />
        <div className="grid gap-3 md:grid-cols-2">
          <input className="field" placeholder="카테고리" {...form.register("category")} />
          <select className="field" {...form.register("difficulty")}><option value="easy">쉬움</option><option value="medium">보통</option><option value="hard">어려움</option></select>
        </div>
        <textarea className="field min-h-24" placeholder="문제" {...form.register("prompt")} />
        <input className="field" placeholder="정답" {...form.register("correct_answer")} />
        {create.error && <p className="text-sm text-red-600">{errorMessage(create.error)}</p>}
        <button className="btn btn-primary" type="submit">퀴즈 저장</button>
      </form>
    </section>
  );
}

function AIStudio() {
  const [result, setResult] = useState<unknown>();
  const draft = useMutation({
    mutationFn: (event: FormEvent<HTMLFormElement>) => {
      event.preventDefault();
      const form = new FormData(event.currentTarget);
      return api("/ai/quizzes/draft", { method: "POST", body: JSON.stringify({ topic: form.get("topic"), difficulty: form.get("difficulty"), count: Number(form.get("count")), question_type: "multiple_choice" }) });
    },
    onSuccess: setResult,
  });
  return (
    <section className="grid gap-5 lg:grid-cols-[380px_1fr]">
      <form className="panel space-y-3 p-5" onSubmit={(event) => draft.mutate(event)}>
        <h1 className="text-2xl font-bold">AI 스튜디오</h1>
        <input name="topic" className="field" placeholder="주제" />
        <select name="difficulty" className="field"><option value="easy">쉬움</option><option value="medium">보통</option><option value="hard">어려움</option></select>
        <input name="count" className="field" type="number" defaultValue={3} min={1} max={10} />
        <button className="btn btn-primary w-full"><Bot size={18} />초안 생성</button>
        {draft.error && <p className="text-sm text-red-600">{errorMessage(draft.error)}</p>}
      </form>
      <div className="panel min-h-80 p-5">
        <h2 className="mb-3 text-xl font-bold">공개 전 검수</h2>
        <pre className="whitespace-pre-wrap text-sm text-slate-700">{result ? JSON.stringify(result, null, 2) : "생성된 초안과 검수 결과가 여기에 표시됩니다."}</pre>
      </div>
    </section>
  );
}

function Profile() {
  const { user } = useAuth();
  if (!user) return null;
  return <section className="panel max-w-xl p-5"><img src={user.profile_image} className="mb-4 h-32 w-32 rounded-lg object-cover" /><h1 className="text-2xl font-bold">{user.name}</h1><p className="text-slate-600">{user.email}</p></section>;
}

type AdminTab = "reports" | "quizzes";

function AdminDashboard() {
  const [tab, setTab] = useState<AdminTab>("reports");
  const queryClient = useQueryClient();
  const { data: quizzes = [] } = useQuery({ queryKey: ["admin-quizzes"], queryFn: () => api<Quiz[]>("/admin/quizzes") });
  const { data: reports = [] } = useQuery({ queryKey: ["admin-reports"], queryFn: () => api<AdminReport[]>("/admin/reports") });

  const refreshAdminData = () => {
    queryClient.invalidateQueries({ queryKey: ["admin-quizzes"] });
    queryClient.invalidateQueries({ queryKey: ["admin-reports"] });
  };

  const updateQuizStatus = useMutation({
    mutationFn: ({ quizId, status }: { quizId: number; status: string }) => api<Quiz>(`/admin/quizzes/${quizId}?status=${encodeURIComponent(status)}`, { method: "PATCH" }),
    onSuccess: refreshAdminData,
  });
  const deleteQuiz = useMutation({
    mutationFn: (quizId: number) => api<{ ok: boolean }>(`/quizzes/${quizId}`, { method: "DELETE" }),
    onSuccess: refreshAdminData,
  });
  const updateReportStatus = useMutation({
    mutationFn: ({ reportId, status }: { reportId: number; status: string }) => api<{ ok: boolean }>(`/admin/reports/${reportId}?status=${encodeURIComponent(status)}`, { method: "PATCH" }),
    onSuccess: refreshAdminData,
  });

  const tabs: { id: AdminTab; label: string; icon: ReactNode }[] = [
    { id: "reports", label: "신고 관리", icon: <AlertTriangle size={16} /> },
    { id: "quizzes", label: "퀴즈 관리", icon: <BookOpen size={16} /> },
  ];

  return (
    <section className="space-y-5">
      <div>
        <p className="text-sm font-semibold uppercase tracking-wide text-leaf">관리자 페이지</p>
        <h1 className="mt-1 text-3xl font-bold text-bark">신고와 퀴즈만 관리합니다</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-600">
          사용자가 신고한 퀴즈를 확인하고, 문제가 있는 퀴즈는 퀴즈 관리에서 비공개로 돌리거나 삭제하세요.
        </p>
      </div>
      <div className="flex flex-wrap gap-2">
        {tabs.map((item) => (
          <button key={item.id} className={`btn ${tab === item.id ? "btn-primary" : "btn-secondary"}`} onClick={() => setTab(item.id)}>
            {item.icon}
            {item.label}
          </button>
        ))}
      </div>

      {tab === "reports" && <AdminReports reports={reports} onStatusChange={(reportId, status) => updateReportStatus.mutate({ reportId, status })} />}
      {tab === "quizzes" && (
        <AdminQuizzes
          quizzes={quizzes}
          onDelete={(quizId) => deleteQuiz.mutate(quizId)}
          onStatusChange={(quizId, status) => updateQuizStatus.mutate({ quizId, status })}
        />
      )}
    </section>
  );
}

function AdminQuizzes({ quizzes, onDelete, onStatusChange }: { quizzes: Quiz[]; onDelete: (quizId: number) => void; onStatusChange: (quizId: number, status: string) => void }) {
  if (!quizzes.length) return <p className="rounded-lg bg-mist p-4 text-slate-600">퀴즈가 없습니다.</p>;
  return (
    <div className="panel overflow-x-auto">
      <table className="w-full min-w-[840px] text-left text-sm">
        <thead className="border-b border-emerald-100 text-xs uppercase tracking-wide text-slate-500">
          <tr>
            <th className="px-4 py-3">퀴즈</th>
            <th className="px-4 py-3">작성자</th>
            <th className="px-4 py-3">난이도</th>
            <th className="px-4 py-3">상태</th>
            <th className="px-4 py-3">풀이 현황</th>
            <th className="px-4 py-3">관리</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-emerald-100">
          {quizzes.map((quiz) => (
            <tr key={quiz.id}>
              <td className="px-4 py-3">
                <Link className="font-semibold text-canopy hover:underline" to={`/quizzes/${quiz.id}`}>{quiz.title}</Link>
                <p className="line-clamp-1 text-xs text-slate-500">{quiz.description}</p>
              </td>
              <td className="px-4 py-3 text-slate-600">{quiz.author.name}</td>
              <td className="px-4 py-3 text-slate-600">{difficultyLabel(quiz.difficulty)}</td>
              <td className="px-4 py-3">
                <select className="field max-w-44" value={quiz.status} onChange={(event) => onStatusChange(quiz.id, event.target.value)}>
                  {quizStatusOptions.map((status) => <option key={status} value={status}>{quizStatusLabel(status)}</option>)}
                </select>
              </td>
              <td className="px-4 py-3 text-slate-500">{quiz.times_taken}회 풀이 · 평균 {quiz.average_score}%</td>
              <td className="px-4 py-3">
                <button
                  className="btn border border-red-200 bg-white text-red-600 hover:bg-red-50"
                  onClick={() => {
                    if (window.confirm("이 퀴즈를 삭제할까요?")) onDelete(quiz.id);
                  }}
                >
                  <Trash2 size={16} />
                  삭제
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function AdminReports({ reports, onStatusChange }: { reports: AdminReport[]; onStatusChange: (reportId: number, status: string) => void }) {
  if (!reports.length) return <p className="rounded-lg bg-mist p-4 text-slate-600">접수된 신고가 없습니다.</p>;
  return (
    <div className="grid gap-3">
      {reports.map((report) => (
        <div className="panel grid gap-3 p-4 lg:grid-cols-[1fr_180px]" key={report.id}>
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wide text-leaf">
              <span>신고 #{report.id}</span>
              <span>{new Date(report.created_at).toLocaleDateString("ko-KR")}</span>
            </div>
            <Link className="mt-1 block font-bold text-bark hover:text-canopy" to={`/quizzes/${report.quiz_id}`}>{report.quiz_title}</Link>
            <p className="mt-1 text-sm text-slate-500">신고자: {report.reporter_email}</p>
            <p className="mt-3 text-sm text-slate-700">{report.reason}</p>
          </div>
          <div className="flex items-start lg:justify-end">
            <select className="field max-w-44" value={report.status} onChange={(event) => onStatusChange(report.id, event.target.value)}>
              {reportStatusOptions.map((status) => <option key={status} value={status}>{reportStatusLabel(status)}</option>)}
            </select>
          </div>
        </div>
      ))}
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Shell />
    </AuthProvider>
  );
}
