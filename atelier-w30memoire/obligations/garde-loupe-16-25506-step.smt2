; OBLIGATION garde-loupe-16-25506-step — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_t () Int)
(declare-fun base_t1 () Int)
(assert
 (and (>= (+ base_t 4096) 57344) (<= (+ (+ base_t 4096) 960) 58304)))
(assert
 (= base_t1 base_t))
(assert
 (let (($x20 (and (>= (+ base_t1 4096) 57344) (<= (+ (+ base_t1 4096) 960) 58304))))
(not $x20)))
(check-sat)
