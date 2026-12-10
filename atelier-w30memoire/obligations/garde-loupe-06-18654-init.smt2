; OBLIGATION garde-loupe-06-18654-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 57340))
(assert
 (let (($x80 (and (>= (+ base_init 4) 57344) (<= (+ (+ base_init 4) 960) 58304))))
(not $x80)))
(check-sat)
