import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router } from '@angular/router';
import { AuthService } from '../../nucleo/servicios/auth.service';
import {
  LucideAngularModule,
  Download,
  AlertTriangle,
  Package,
  TrendingUp,
  TrendingDown,
  type LucideIconData
} from 'lucide-angular';

type StockStatus = 'Stock Bajo' | 'Sin Stock';
type MovementType = 'ENTRADA' | 'SALIDA';

interface StatCard {
  label: string;
  value: string;
  icon: LucideIconData;
  tone: 'purple' | 'cyan' | 'orange' | 'red';
}

interface LowStockItem {
  codigo: string;
  modelo: string;
  talla: string;
  color: string;
  stock: number;
  minimo: number;
  proveedor: string;
  estado: StockStatus;
}

interface RecentMovement {
  fecha: string;
  tipo: MovementType;
  modelo: string;
  talla: string;
  cantidad: string;
  usuario: string;
}

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [CommonModule, LucideAngularModule],
  templateUrl: './home.html',
  styleUrl: './home.css'
})
export class HomeComponent {
  readonly Download = Download;
  readonly AlertTriangle = AlertTriangle;
  readonly Package = Package;

  constructor(private router: Router, private auth: AuthService) {}

  readonly stats: StatCard[] = [
    { label: 'Total Calzado', value: '1,247', icon: Package, tone: 'purple' },
    { label: 'En Stock', value: '1,089', icon: TrendingUp, tone: 'cyan' },
    { label: 'Stock Bajo', value: '42', icon: AlertTriangle, tone: 'orange' },
    { label: 'Sin Stock', value: '116', icon: TrendingDown, tone: 'red' }
  ];

  readonly lowStockItems: LowStockItem[] = [
    {
      codigo: 'CAL002',
      modelo: 'Bota Clásica',
      talla: '42',
      color: 'Negro',
      stock: 8,
      minimo: 15,
      proveedor: 'Cueros Alzate',
      estado: 'Stock Bajo'
    },
    {
      codigo: 'CAL005',
      modelo: 'Zapato Ejecutivo',
      talla: '41',
      color: 'Café',
      stock: 0,
      minimo: 10,
      proveedor: 'Proveedores XYZ',
      estado: 'Sin Stock'
    },
    {
      codigo: 'CAL012',
      modelo: 'Sandalia Casual',
      talla: '38',
      color: 'Beige',
      stock: 12,
      minimo: 20,
      proveedor: 'Calzado Premium',
      estado: 'Stock Bajo'
    },
    {
      codigo: 'CAL018',
      modelo: 'Deportivo Runner',
      talla: '43',
      color: 'Azul',
      stock: 5,
      minimo: 15,
      proveedor: 'Sport Shoes Co.',
      estado: 'Stock Bajo'
    },
    {
      codigo: 'CAL023',
      modelo: 'Botín Formal',
      talla: '40',
      color: 'Negro',
      stock: 0,
      minimo: 12,
      proveedor: 'Cueros Alzate',
      estado: 'Sin Stock'
    }
  ];

  readonly recentMovements: RecentMovement[] = [
    {
      fecha: '2026-02-15 14:30',
      tipo: 'ENTRADA',
      modelo: 'Zapato Formal Oxford',
      talla: '43',
      cantidad: '+20',
      usuario: 'Juan Pérez'
    },
    {
      fecha: '2026-02-15 11:20',
      tipo: 'SALIDA',
      modelo: 'Bota de Cuero Premium',
      talla: '42',
      cantidad: '-5',
      usuario: 'María García'
    },
    {
      fecha: '2026-02-14 16:45',
      tipo: 'ENTRADA',
      modelo: 'Sandalia Verano',
      talla: '38',
      cantidad: '+30',
      usuario: 'Carlos López'
    },
    {
      fecha: '2026-02-14 09:15',
      tipo: 'SALIDA',
      modelo: 'Deportivo Sport Max',
      talla: '41',
      cantidad: '-8',
      usuario: 'Ana Martínez'
    }
  ];

  getStatToneClass(tone: StatCard['tone']): string {
    const classes: Record<StatCard['tone'], string> = {
      purple: 'tone-purple',
      cyan: 'tone-cyan',
      orange: 'tone-orange',
      red: 'tone-red'
    };

    return classes[tone];
  }

  getStockStatusClass(status: StockStatus): string {
    return status === 'Sin Stock' ? 'status-out' : 'status-low';
  }

  getMovementTypeClass(type: MovementType): string {
    return type === 'ENTRADA' ? 'type-in' : 'type-out';
  }

  getQuantityClass(quantity: string): string {
    return quantity.startsWith('+') ? 'qty-in' : 'qty-out';
  }

  private basePath(): string {
    return this.auth.isUsuario() ? '/usuario' : '';
  }

  goToInventory(): void {
    this.router.navigate([`${this.basePath()}/calzado`]);
  }

  verHistorialCompleto(): void {
    this.router.navigate([`${this.basePath()}/movimiento-stock`]);
  }
}
