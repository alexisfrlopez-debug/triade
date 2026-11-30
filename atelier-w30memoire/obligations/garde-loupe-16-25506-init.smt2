; OBLIGATION garde-loupe-16-25506-init — W30MEMOIRE (Axe 4, la vague 30)
; la négation de la conclusion est assertée : UNSAT = la preuve
; benchmark generated from python API
(set-info :status unknown)
(declare-fun base_init () Int)
(assert
 (= base_init 53248))
(assert
 (let (($x46 (and (>= (+ base_init 4096) 57344) (<= (+ (+ base_init 4096) 960) 58304))))
(not $x46)))
(check-sat)
