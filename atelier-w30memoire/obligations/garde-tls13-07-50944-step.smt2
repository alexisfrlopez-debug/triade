; OBLIGATION garde-tls13-07-50944-step — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_t () Int)
(declare-fun base_t1 () Int)
(assert
 (and (>= (+ base_t 8) 5242880) (<= (+ (+ base_t 8) 4096) 5246976)))
(assert
 (= base_t1 base_t))
(assert
 (let (($x130 (and (>= (+ base_t1 8) 5242880) (<= (+ (+ base_t1 8) 4096) 5246976))))
(not $x130)))
(check-sat)
