; OBLIGATION garde-loupe-06-18474-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 57332))
(assert
 (let (($x115 (and (>= (+ base_init 12) 57344) (<= (+ (+ base_init 12) 960) 58304))))
(not $x115)))
(check-sat)
