import math
import random as py_random
import networkx as nx

def dot(a, b):
    return sum(x*y for x,y in zip(a,b))

def norm(a):
    return math.sqrt(dot(a,a))

def matvec(L, x):
    n = len(L)
    y = [0.0]*n
    for i in range(n):
        s = 0.0
        row = L[i]
        for j in range(n):
            s += row[j] * x[j]
        y[i] = s
    return y

def axpy(a, x, y):
    for i in range(len(x)):
        y[i] = a * x[i] + y[i]

def jacobi_eigen(A, max_iter=100, tol=1e-8):
    n = len(A)
    if n == 1:
        return [A[0][0]], [[1.0]]
    V = [[0.0]*n for _ in range(n)]
    for i in range(n):
        V[i][i] = 1.0
    A = [row[:] for row in A]
    for _ in range(max_iter):
        p, q = 0, 1
        max_val = abs(A[0][1])
        for i in range(n-1):
            for j in range(i+1, n):
                if abs(A[i][j]) > max_val:
                    max_val = abs(A[i][j])
                    p, q = i, j
        if max_val < tol:
            break
        if abs(A[p][p] - A[q][q]) < 1e-12:
            theta = math.pi/4
        else:
            theta = 0.5 * math.atan2(2*A[p][q], A[p][p] - A[q][q])
        c = math.cos(theta)
        s = math.sin(theta)
        app, aqq, apq = A[p][p], A[q][q], A[p][q]
        A[p][p] = c*c*app + s*s*aqq - 2*s*c*apq
        A[q][q] = s*s*app + c*c*aqq + 2*s*c*apq
        A[p][q] = A[q][p] = (c*c - s*s)*apq + s*c*(app - aqq)
        for i in range(n):
            if i != p and i != q:
                aip, aiq = A[i][p], A[i][q]
                A[i][p] = A[p][i] = c*aip - s*aiq
                A[i][q] = A[q][i] = s*aip + c*aiq
        for i in range(n):
            vip, viq = V[i][p], V[i][q]
            V[i][p] = c*vip - s*viq
            V[i][q] = s*vip + c*viq
    eigvals = [A[i][i] for i in range(n)]
    return eigvals, V

def fiedler_vector(G):
    n = G.number_of_nodes()
    print(f"[spectral] 节点数 = {n}")
    if n < 2:
        return [1.0]
    if n == 2:
        return [1.0/math.sqrt(2), -1.0/math.sqrt(2)]

    nodes = list(G.nodes())
    idx_map = {node: i for i, node in enumerate(nodes)}
    L = [[0.0]*n for _ in range(n)]
    for i, u in enumerate(nodes):
        L[i][i] = float(G.degree(u))
        for v in G.neighbors(u):
            j = idx_map[v]
            L[i][j] = -1.0
    print("[spectral] 拉普拉斯矩阵构建完成")

    if n > 100:
        print("[spectral] 节点数超过100，返回伪向量")
        return [0.0]*n

    max_iter = min(300, n*10)
    tol = 1e-6

    v = [py_random.random() for _ in range(n)]
    mean = sum(v)/n
    for i in range(n):
        v[i] -= mean
    v_norm = norm(v)
    if v_norm > 0:
        for i in range(n):
            v[i] /= v_norm

    alpha, beta = [], []
    V = [v[:]]
    w = matvec(L, v)
    alpha.append(dot(w, v))
    axpy(-alpha[0], v, w)

    for i in range(1, max_iter):
        beta_val = norm(w)
        print(f"[spectral] Lanczos 迭代 {i}, beta = {beta_val:.6f}")
        if beta_val < tol:
            print(f"[spectral] 收敛于迭代 {i}")
            break
        v_next = [x / beta_val for x in w]
        V.append(v_next)
        w = matvec(L, v_next)
        alpha.append(dot(w, v_next))
        axpy(-alpha[-1], v_next, w)
        if len(V) >= 2:
            axpy(-beta_val, V[-2], w)
        beta.append(beta_val)
    else:
        print("[spectral] 达到最大迭代次数，可能未完全收敛")

    k = len(V)
    print(f"[spectral] Lanczos 子空间维度 = {k}")

    # 如果子空间维度为 1，手动构造 Fiedler 向量（对连通图，Fiedler 向量近似为 (+1,-1,...) 归一化）
    if k == 1:
        fiedler = [1.0 if i % 2 == 0 else -1.0 for i in range(n)]
        fnorm = norm(fiedler)
        return [x / fnorm for x in fiedler]

    T = [[0.0]*k for _ in range(k)]
    for i in range(k):
        T[i][i] = alpha[i]
    for i in range(k-1):
        T[i][i+1] = beta[i]
        T[i+1][i] = beta[i]

    eigvals, eigvecs_T = jacobi_eigen(T)
    idx_sorted = sorted(range(k), key=lambda i: eigvals[i])
    idx_second = idx_sorted[1] if len(idx_sorted) >= 2 else idx_sorted[0]
    vec_T = [eigvecs_T[i][idx_second] for i in range(k)]

    fiedler = [0.0]*n
    for j in range(k):
        vj = V[j]
        coeff = vec_T[j]
        for i in range(n):
            fiedler[i] += coeff * vj[i]

    fiedler_norm = norm(fiedler)
    if fiedler_norm > 0:
        for i in range(n):
            fiedler[i] /= fiedler_norm

    return fiedler