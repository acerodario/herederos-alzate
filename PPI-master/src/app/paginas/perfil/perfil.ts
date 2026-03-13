import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { LucideAngularModule, User, Mail, Phone, MapPin, Building, Calendar, Edit2, Save, X } from 'lucide-angular';
import { AuthService } from '../../nucleo/servicios/auth.service';

interface UserProfile {
  nombreCompleto: string;
  apellidoCompleto: string;
  usuario: string;
  cedula: string;
  correoPersonal: string;
  fechaIngreso: string;
  rol: string;
}

@Component({
  selector: 'app-perfil',
  standalone: true,
  imports: [CommonModule, FormsModule, LucideAngularModule],
  templateUrl: './perfil.html',
  styleUrls: ['./perfil.css']
})
export class Perfil {

  // Íconos
  readonly UserIcon = User;
  readonly Mail = Mail;
  readonly Phone = Phone;
  readonly MapPin = MapPin;
  readonly Building = Building;
  readonly Calendar = Calendar;
  readonly Edit2 = Edit2;
  readonly Save = Save;
  readonly X = X;

  // Estado de edición
  isEditing = false;

  // Datos reales del perfil
  profile: UserProfile;

  // Objeto temporal para el formulario
  editForm: UserProfile;

  constructor(private auth: AuthService) {
    const nombre = this.auth.getUserName();
    const rol = this.auth.isAdmin() ? 'Administrador Principal' : 'Empleado';
    const usuario = this.auth.isAdmin() ? 'Juan_david23231' : 'lucasloteo';

    this.profile = {
      nombreCompleto: nombre.split(' ')[0] || nombre,
      apellidoCompleto: nombre.split(' ').slice(1).join(' ') || '',
      usuario: usuario,
      cedula: '1020304050',
      correoPersonal: `${usuario.toLowerCase()}@herederos.com`,
      fechaIngreso: '15/03/2022',
      rol: rol
    };

    this.editForm = { ...this.profile };
  }

  isUsuario(): boolean {
    return this.auth.isUsuario();
  }

  toggleEdit() {
    if (!this.isEditing) {
      // Entrar en modo edición: clonamos los datos actuales
      this.editForm = { ...this.profile };
      this.isEditing = true;
    } else {
      // Cancelar edición
      this.isEditing = false;
    }
  }

  saveProfile() {
    // Guardar cambios: actualizamos el perfil principal
    this.profile = { ...this.editForm };
    this.isEditing = false;
    // Aquí iría el llamado a la API o servicio si correspondiera.
  }
}
