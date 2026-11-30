; OBLIGATION garde-loupe-10-20385-step — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_t () Int)
(declare-fun base_t1 () Int)
(assert
 (and (>= (+ base_t 1) 57344) (<= (+ (+ base_t 1) 960) 58304)))
(assert
 (= base_t1 base_t))
(assert
 (let (($x91 (and (>= (+ base_t1 1) 57344) (<= (+ (+ base_t1 1) 960) 58304))))
(not $x91)))
(check-sat)
