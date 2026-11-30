; OBLIGATION garde-tls13-07-50960-step — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_t () Int)
(declare-fun base_t1 () Int)
(assert
 (and (>= (+ base_t 24) 5242880) (<= (+ (+ base_t 24) 4096) 5246976)))
(assert
 (= base_t1 base_t))
(assert
 (let (($x27 (and (>= (+ base_t1 24) 5242880) (<= (+ (+ base_t1 24) 4096) 5246976))))
(not $x27)))
(check-sat)
