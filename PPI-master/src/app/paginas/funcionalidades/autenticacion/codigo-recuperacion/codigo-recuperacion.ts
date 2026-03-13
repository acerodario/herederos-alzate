import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { ActivatedRoute, Router, RouterModule } from '@angular/router';

@Component({
  selector: 'app-codigo-recuperacion',
  imports: [CommonModule, ReactiveFormsModule, RouterModule],
  templateUrl: './codigo-recuperacion.html',
  styleUrl: './codigo-recuperacion.css',
})
export class CodigoRecuperacion {
  usuario = '';
  feedback = '';

  otpForm;

  constructor(
    private fb: FormBuilder,
    private router: Router,
    private route: ActivatedRoute
  ) {
    this.otpForm = this.fb.group({
      otp: ['', [Validators.required, Validators.minLength(4), Validators.maxLength(8)]]
    });

    this.route.queryParamMap.subscribe(params => {
      this.usuario = params.get('usuario') ?? '';
    });
  }

  volverLogin() {
    this.router.navigate(['/login']);
  }

  verificarCodigo() {
    if (this.otpForm.invalid) {
      this.otpForm.markAllAsTouched();
      return;
    }

    this.feedback = 'Código verificado correctamente.';
    this.router.navigate(['/nueva-contrasena'], {
      queryParams: { usuario: this.usuario }
    });
  }

}
