import 'dart:convert';
import 'package:flutter/material.dart';
import '../constants/constants.dart' as cst;
import '../api/hivebox/hive_box_api.dart' as hb;
import 'package:http/http.dart' as http;

class EventosScreen extends StatefulWidget {
  @override
  _EventosScreenState createState() => _EventosScreenState();
}

class _EventosScreenState extends State<EventosScreen> {
  List<Map<String, dynamic>> _assignedEvents = [];
  List<Map<String, dynamic>> _availableEvents = [];
  Map<String, dynamic>? user;
  int? currentUserId;
  bool isLoading = true;
  String? _errorMsg;

  @override
  void initState() {
    super.initState();
    _init();
  }

  Future<void> _init() async {
    await fetchUserData();
    await _fetchEvents();
  }

  Widget _emptyMessage(String text) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 12.0, horizontal: 8.0),
      child: Text(
        text,
        style: TextStyle(
          fontFamily: 'Poppins',
          fontSize: 16,
          fontWeight: FontWeight.w300,
          color: Colors.black,
        ),
      ),
    );
  }

  Future<void> fetchUserData() async {
    try {
      final token = await _getToken();
      final response = await http.get(
        Uri.parse(cst.uriUser),
        headers: {cst.authHeader: '${cst.authTokenType} $token'},
      );

      if (response.statusCode == 200) {
        setState(() {
          user = json.decode(response.body);
          // guardar currentUserId para uso posterior
          currentUserId = _extractUserId(user);
          isLoading = false;
        });
      } else {
        throw Exception('Error al cargar los datos del usuario');
      }
    } catch (e) {
      print(e);
      setState(() {
        isLoading = false;
        _errorMsg = e.toString();
      });
    }
  }

  int? _extractUserId(Map<String, dynamic>? userJson) {
    if (userJson == null) return null;
    final pk = userJson['pk'] ?? userJson['id'] ?? userJson['user_id'];
    if (pk is int) return pk;
    if (pk is String) return int.tryParse(pk);
    return null;
  }

  Future<String> _getToken() async {
    String token = await hb.getFromBox(boxName: cst.tokenBoxName, key: cst.accessKey);
    if (token.isEmpty) {
      throw Exception('Error: Missing access token.');
    }
    return token;
  }

  Future<void> _fetchEvents() async {
    setState(() {
      isLoading = true;
      _errorMsg = null;
    });

    try {
      final token = await _getToken();
      final url = Uri.parse('${cst.uriTasksList}?show_profile=true');
      final response = await http.get(url, headers: {cst.authHeader: '${cst.authTokenType} $token'});

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        final events = (data['events'] as List?) ?? [];

        final List<Map<String, dynamic>> assigned = [];
        final List<Map<String, dynamic>> available = [];

        final int? id = currentUserId;

        for (var ev in events) {
          final Map<String, dynamic> event = Map<String, dynamic>.from(ev);
          final users = event['users'];

          bool containsUser = false;
          if (users is Map && id != null) {
            containsUser = users.containsKey(id.toString()) || users.containsKey(id);

            if (!containsUser) {
              for (var entry in users.entries) {
                final val = entry.value;
                try {
                  if (val is Map && val['profile'] is Map) {
                    final profile = val['profile'] as Map<String, dynamic>;
                    final uid = profile['user'] ?? profile['id'];
                    if (uid != null && (uid is int ? uid == id : int.tryParse(uid.toString()) == id)) {
                      containsUser = true;
                      break;
                    }
                  }
                } catch (e) {
                  // ignore
                }
              }
            }
          }

          if (containsUser) {
            assigned.add(event);
          } else {
            available.add(event);
          }
        }

        setState(() {
          _assignedEvents = assigned;
          _availableEvents = available;
          isLoading = false;
        });
      } else {
        throw Exception('Error: Failed to fetch tasks. Status code: ${response.statusCode}');
      }
    } catch (e) {
      setState(() {
        isLoading = false;
        _errorMsg = e.toString();
      });
    }
  }

  Future<bool> _assignUserToEvent(int eventId) async {
    final int? userId = currentUserId;
    if (userId == null) {
      _showSimpleDialog('Error', 'No se ha podido obtener el id del usuario.');
      return false;
    }

    try {
      final token = await _getToken();
      final url = Uri.parse(cst.uriAssignTaskToUser);
      final response = await http.post(
        url,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'task_id': eventId, 'user_id': userId}),
      );

      if (response.statusCode == 200) {
        return true;
      } else {
        // intentar decodificar mensaje
        String msg = response.body;
        try {
          final body = jsonDecode(response.body);
          if (body is Map && body['error'] != null) msg = body['error'].toString();
        } catch (_) {}
        _showSimpleDialog('Error', 'No se pudo asignar al evento: $msg');
        return false;
      }
    } catch (e) {
      _showSimpleDialog('Error de red', e.toString());
      return false;
    }
  }

  // Marca la entrega (acción de alumno) para un evento: hace POST a uriDeliverTask y actualiza el estado localmente a pending
  Future<bool> _deliverEvent(int eventId) async {
    try {
      final token = await _getToken();
      final url = Uri.parse(cst.uriDeliverTask);
      final response = await http.post(
        url,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: jsonEncode({'task_id': eventId}),
      );

      if (response.statusCode >= 200 && response.statusCode < 300) {
        // actualizar estado local: añadir/actualizar entry en users map para currentUserId
        if (currentUserId != null) {
          setState(() {
            for (var ev in _assignedEvents) {
              if ((ev['id'] is int ? ev['id'] : int.tryParse(ev['id'].toString())) == eventId) {
                final users = (ev['users'] is Map) ? ev['users'] as Map : <dynamic, dynamic>{};
                final key = currentUserId.toString();
                final today = DateTime.now().toIso8601String().split('T').first; // YYYY-MM-DD
                users[key] = users[key] is Map ? Map.of(users[key]) : {};
                users[key]['assignment_date'] = users[key]['assignment_date'] ?? today;
                users[key]['deliver_date'] = today;
                users[key]['completion_date'] = null;
                users[key]['rejection_reason'] = null;
                users[key]['objective_id'] = ev['objective'] ?? users[key]['objective_id'];
                ev['users'] = users;
                break;
              }
            }
          });
        }

        return true;
      } else {
        print('Error delivering event: ${response.statusCode} ${response.body}');
        return false;
      }
    } catch (e) {
      print(e);
      return false;
    }
  }

  void _showSimpleDialog(String title, String message) {
    showDialog(
      context: context,
      builder: (context) {
        return AlertDialog(
          title: Center(
            child: Text(
              title,
              style: TextStyle(fontFamily: 'Poppins', color: Color(0xff2d3f69), fontWeight: FontWeight.bold),
            ),
          ),
          content: Text(
            message,
            textAlign: TextAlign.center,
            style: TextStyle(fontFamily: 'Poppins'),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: Text('Aceptar'),
            ),
          ],
        );
      },
    );
  }

  Future<bool?> _showConfirmDeliverDialog(Map<String, dynamic> event) {
    final title = event['cabecera'] ?? 'evento';
    return showDialog<bool>(
      context: context,
      builder: (context) {
        return AlertDialog(
          title: Center(
            child: Text(
              'Confirmación',
              style: TextStyle(fontFamily: 'Poppins', fontSize: 20, fontWeight: FontWeight.bold, color: Color(0xff2d3f69)),
            ),
          ),
          content: Text(
            '¿Está seguro de que desea completar el evento $title?',
            textAlign: TextAlign.center,
            style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black),
          ),
          actions: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                ElevatedButton(
                  onPressed: () {
                    Navigator.of(context).pop(true);
                  },
                  style: ElevatedButton.styleFrom(backgroundColor: const Color(0xff2d3f69), foregroundColor: Colors.white),
                  child: Text('Aceptar'),
                ),
                TextButton(
                  onPressed: () => Navigator.of(context).pop(false),
                  child: Text('Cancelar'),
                ),
              ],
            ),
          ],
        );
      },
    );
  }

  Widget _buildEventTile(Map<String, dynamic> event, bool isAssigned) {
    final title = event['cabecera'] ?? 'Sin título';

    // Compute user-specific state
    Map? usersMap;
    try {
      final u = event['users'];
      if (u is Map) usersMap = u;
    } catch (_) {
      usersMap = null;
    }

    bool hasDeliver = false;
    bool hasCompletion = false;
    bool hasRejection = false;
    String? rejectionReason;

    if (isAssigned && usersMap != null && currentUserId != null) {
      final entry = usersMap[currentUserId.toString()] ?? usersMap[currentUserId];
      if (entry is Map) {
        final deliver = entry['deliver_date'];
        final completion = entry['completion_date'];
        final rejection = entry['rejection_reason'];
        hasDeliver = deliver != null;
        hasCompletion = completion != null;
        hasRejection = rejection != null && rejection.toString().isNotEmpty;
        rejectionReason = rejection?.toString();
      }
    }

    final isRejected = !hasDeliver && hasCompletion && hasRejection;
    final isCompleted = hasDeliver && hasCompletion && !hasRejection;
    final isPending = hasDeliver && !hasCompletion && !hasRejection;

    Icon? trailingIcon;
    if (isCompleted) {
      trailingIcon = Icon(Icons.check_circle, color: Colors.green);
    } else if (isPending) {
      trailingIcon = Icon(Icons.hourglass_empty, color: Colors.orange);
    } else if (isRejected) {
      trailingIcon = Icon(Icons.cancel, color: Colors.red);
    } else {
      trailingIcon = null;
    }

    return ListTile(
      title: Text(
        title,
        style: TextStyle(
          fontFamily: 'Poppins',
          color: Color(0xff2d3f69),
        ),
      ),
      trailing: trailingIcon,
      onTap: () {
        showDialog(
          context: context,
          builder: (context) {
            final cuerpo = event['cuerpo'] ?? '';
            final ubicacion = event['ubicacion'] ?? 'No disponible';
            final fechaInicio = event['fecha_inicio'] ?? event['fecha'] ?? 'No disponible';
            final fechaFin = event['fecha_fin'] ?? 'No disponible';
            final puntos = event['puntos']?.toString() ?? '0';

            int numeroIntegrantes = 0;
            try {
              if (event['numero_integrantes'] != null) {
                numeroIntegrantes = event['numero_integrantes'] is int
                    ? event['numero_integrantes'] as int
                    : int.tryParse(event['numero_integrantes'].toString()) ?? 0;
              } else {
                final users = event['users'];
                if (users is Map) numeroIntegrantes = users.length;
              }
            } catch (_) {
              numeroIntegrantes = 0;
            }

            final int? limiteInt = event['limite_integrantes'] != null
                ? (event['limite_integrantes'] is int ? event['limite_integrantes'] as int : int.tryParse(event['limite_integrantes'].toString()))
                : null;

            final bool isFull = (limiteInt != null) ? numeroIntegrantes >= limiteInt : false;
            final String integrantesText = limiteInt != null ? '${numeroIntegrantes}/${limiteInt.toString()}' : '${numeroIntegrantes}/-';
            final String integrantesDisplay = isFull ? '$integrantesText (Lleno)' : integrantesText;

            return AlertDialog(
              title: Center(
                child: Text(
                  title,
                  style: TextStyle(
                    fontFamily: 'Poppins',
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                    color: Color(0xff2d3f69),
                  ),
                ),
              ),
              content: SingleChildScrollView(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  crossAxisAlignment: CrossAxisAlignment.center,
                  children: [
                    RichText(
                      textAlign: TextAlign.center,
                      text: TextSpan(
                        children: [
                          TextSpan(text: 'Descripción: ', style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black)),
                          TextSpan(text: cuerpo, style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black)),
                        ],
                      ),
                    ),
                    SizedBox(height: 10),
                    RichText(
                      textAlign: TextAlign.center,
                      text: TextSpan(
                        children: [
                          TextSpan(text: 'Ubicación: ', style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black)),
                          TextSpan(text: ubicacion, style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black)),
                        ],
                      ),
                    ),
                    SizedBox(height: 10),
                    RichText(
                      textAlign: TextAlign.center,
                      text: TextSpan(
                        children: [
                          TextSpan(text: 'Fecha de inicio: ', style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black)),
                          TextSpan(text: fechaInicio, style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black)),
                        ],
                      ),
                    ),
                    SizedBox(height: 10),
                    RichText(
                      textAlign: TextAlign.center,
                      text: TextSpan(
                        children: [
                          TextSpan(text: 'Fecha de fin: ', style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black)),
                          TextSpan(text: fechaFin, style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black)),
                        ],
                      ),
                    ),
                    SizedBox(height: 10),
                    RichText(
                      textAlign: TextAlign.center,
                      text: TextSpan(
                        children: [
                          TextSpan(text: 'Integrantes: ', style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black)),
                          TextSpan(text: integrantesDisplay, style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: isFull ? Colors.red : Colors.black)),
                        ],
                      ),
                    ),
                    SizedBox(height: 10),
                    RichText(
                      textAlign: TextAlign.center,
                      text: TextSpan(
                        children: [
                          TextSpan(text: 'Puntos: ', style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.black)),
                          TextSpan(text: puntos, style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w300, color: Colors.black)),
                        ],
                      ),
                    ),
                    SizedBox(height: 10),
                    if (isRejected && rejectionReason != null) ...[
                      SizedBox(height: 8),
                      Text('Motivo de rechazo:', textAlign: TextAlign.center, style: TextStyle(fontFamily: 'Poppins', fontSize: 16, fontWeight: FontWeight.w400, color: Colors.red)),
                      SizedBox(height: 4),
                      Text(rejectionReason!, textAlign: TextAlign.center, style: TextStyle(fontFamily: 'Poppins', fontSize: 14, color: Colors.red)),
                    ],
                  ],
                ),
              ),
              actionsPadding: const EdgeInsets.symmetric(horizontal: 12.0, vertical: 8.0),
              actions: [
                // Buttons depend on state and whether event is assigned/available
                if (isAssigned) ...[
                  if (isPending || isCompleted) ...[
                    // only Close centered
                    Center(
                      child: TextButton(
                        onPressed: () => Navigator.of(context).pop(),
                        child: Text('Cerrar', style: TextStyle(fontFamily: 'Poppins')),
                      ),
                    ),
                  ] else if (isRejected) ...[
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        TextButton(
                          onPressed: () async {
                            Navigator.of(context).pop(); // cerrar info
                            final confirmed = await _showConfirmDeliverDialog(event);
                            if (confirmed == true) {
                              final ok = await _deliverEvent(event['id'] is int ? event['id'] : int.parse(event['id'].toString()));
                              if (ok) {
                                await _fetchEvents();
                                ScaffoldMessenger.of(this.context).showSnackBar(SnackBar(content: Text('Evento marcado como pendiente')));
                              }
                            }
                          },
                          child: Text('Completar', style: TextStyle(fontFamily: 'Poppins', color: Color(0xff2d3f69))),
                        ),
                        TextButton(
                          onPressed: () => Navigator.of(context).pop(),
                          child: Text('Cerrar', style: TextStyle(fontFamily: 'Poppins')),
                        ),
                      ],
                    ),
                  ] else ...[
                    // assigned & base state -> show Confirm flow
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        TextButton(
                          onPressed: () async {
                            Navigator.of(context).pop(); // cerrar info
                            final confirmed = await _showConfirmDeliverDialog(event);
                            if (confirmed == true) {
                              final ok = await _deliverEvent(event['id'] is int ? event['id'] : int.parse(event['id'].toString()));
                              if (ok) {
                                await _fetchEvents();
                                ScaffoldMessenger.of(this.context).showSnackBar(SnackBar(content: Text('Evento marcado como pendiente')));
                              }
                            }
                          },
                          child: Text('Completar', style: TextStyle(fontFamily: 'Poppins', color: Color(0xff2d3f69))),
                        ),
                        TextButton(
                          onPressed: () => Navigator.of(context).pop(),
                          child: Text('Cerrar', style: TextStyle(fontFamily: 'Poppins')),
                        ),
                      ],
                    ),
                  ],
                ] else ...[
                  // available events: if full -> only Close (right); else Assign (left) + Close (right)
                  if (isFull) ...[
                    Align(
                      alignment: Alignment.centerRight,
                      child: TextButton(
                        onPressed: () => Navigator.of(context).pop(),
                        child: Text('Cerrar', style: TextStyle(fontFamily: 'Poppins')),
                      ),
                    ),
                  ] else ...[
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        ElevatedButton(
                          onPressed: () async {
                            Navigator.of(context).pop(); // cerrar info
                            final ok = await _assignUserToEvent(event['id'] is int ? event['id'] : int.parse(event['id'].toString()));
                            if (ok) {
                              await _fetchEvents();
                              ScaffoldMessenger.of(this.context).showSnackBar(SnackBar(content: Text('Evento asignado')));
                            }
                          },
                          style: ElevatedButton.styleFrom(
                            backgroundColor: const Color(0xff2d3f69),
                            foregroundColor: Colors.white,
                          ),
                          child: Text('Asignar', style: TextStyle(fontFamily: 'Poppins')),
                        ),
                        TextButton(
                          onPressed: () => Navigator.of(context).pop(),
                          child: Text('Cerrar', style: TextStyle(fontFamily: 'Poppins')),
                        ),
                      ],
                    ),
                  ],
                ],
              ],
            );
          },
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Eventos',
          style: TextStyle(
            fontFamily: 'Poppins',
            fontWeight: FontWeight.bold,
            color: Colors.white,
          ),
        ),
        centerTitle: true,
        backgroundColor: const Color(0xff2d3f69),
        iconTheme: IconThemeData(
          color: Colors.white,
        ),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: isLoading
            ? Center(child: CircularProgressIndicator())
            : _errorMsg != null
                ? Center(child: Text('Error: $_errorMsg'))
                : ListView(
                    children: [
                      ExpansionTile(
                        title: Text(
                          'Eventos asignados',
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        children: _assignedEvents.isEmpty
                            ? [_emptyMessage('No hay eventos asignados.')]
                            : _assignedEvents.map((e) => _buildEventTile(e, true)).toList(),
                      ),
                      SizedBox(height: 12),
                      ExpansionTile(
                        title: Text(
                          'Eventos disponibles',
                          style: TextStyle(
                            fontFamily: 'Poppins',
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Color(0xff2d3f69),
                          ),
                        ),
                        children: _availableEvents.isEmpty
                            ? [_emptyMessage('No hay eventos disponibles.')]
                            : _availableEvents.map((e) => _buildEventTile(e, false)).toList(),
                      ),
                    ],
                  ),
      ),
    );
  }
}
