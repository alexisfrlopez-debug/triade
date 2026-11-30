; OBLIGATION garde-loupe-09-23629-step — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_t () Int)
(declare-fun base_t1 () Int)
(assert
 (and (>= (+ base_t 0) 57344) (<= (+ (+ base_t 0) 960) 58304)))
(assert
 (= base_t1 base_t))
(assert
 (let (($x44 (and (>= (+ base_t1 0) 57344) (<= (+ (+ base_t1 0) 960) 58304))))
(not $x44)))
(check-sat)
