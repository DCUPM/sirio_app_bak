import 'package:hive/hive.dart';
part 'events_hive_adapter.g.dart';

@HiveType(typeId: 7)
class EventHive extends HiveObject {
  @HiveField(0)
  final int id;

  @HiveField(1)
  String cabecera;

  @HiveField(2)
  String cuerpo;

  @HiveField(3)
  DateTime fechaInicio;

  @HiveField(4)
  DateTime fechaFin;

  @HiveField(5)
  int limiteIntegrantes;

  @HiveField(6)
  String ubicacion;

  @HiveField(7)
  int tipo; // Use the actual enum value (0 for INDIVIDUAL, etc.)

  @HiveField(8)
  int estado; // Use the actual enum value (0 for INACTIVO, etc.)

  EventHive({
    required this.id,
    required this.cabecera,
    required this.cuerpo,
    required this.fechaInicio,
    required this.fechaFin,
    required this.limiteIntegrantes,
    required this.ubicacion,
    required this.tipo,
    required this.estado,
  });

  factory EventHive.fromJson(Map<String, dynamic> json) {
    return EventHive(
      id: json['id'] ?? 0,
      cabecera: json['cabecera'] ?? '',
      cuerpo: json['cuerpo'] ?? '',
      fechaInicio: DateTime.parse(json['fecha_inicio']),
      fechaFin: DateTime.parse(json['fecha_fin']),
      limiteIntegrantes: json['limite_integrantes'] ?? 1, // Default to 1
      ubicacion: json['ubicacion'] ?? '',
      tipo: json['tipo'] ?? 0, // Default to INDIVIDUAL
      estado: json['estado'] ?? 0, // Default to INACTIVO
    );
  }
}