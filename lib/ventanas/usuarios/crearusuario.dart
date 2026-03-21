// dart
// lib/ventanas/usuarios/crearusuario.dart
import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'dart:convert';
import 'dart:math';
import 'package:http/http.dart' as http;
import '../../constants/constants.dart' as cst;
import '../../api/hivebox/hive_box_api.dart' as hb;

class CrearUsuario extends StatefulWidget {
  @override
  _CrearUsuarioState createState() => _CrearUsuarioState();
}

class _CrearUsuarioState extends State<CrearUsuario> {
  final _formKey = GlobalKey<FormState>();
  final TextEditingController _nombreController = TextEditingController();
  final TextEditingController _apellidosController = TextEditingController();
  final TextEditingController _dniController = TextEditingController();
  final TextEditingController _fechaNacimientoController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();
  final TextEditingController _confirmPasswordController = TextEditingController();
  String _hogar = "1";
  String _rol = "Alumno";

  // Tutors
  List<Map<String, dynamic>> _tutors = [];
  int? _selectedTutorId;
  bool _loadingTutors = true;

  String _generateRandomUsername() {
    const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    final random = Random();
    final threeLetters = List.generate(3, (_) => letters[random.nextInt(letters.length)]).join();
    final twoNumbers = List.generate(2, (_) => random.nextInt(10)).join();
    return '$threeLetters$twoNumbers';
  }

  @override
  void initState() {
    super.initState();
    _fetchTutors();
  }

  Future<void> _fetchTutors() async {
    try {
      String token = await hb.getFromBox(boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }
      final uri = Uri.parse('${cst.uriUserProfile}?tipo=1');
      final response = await http.get(uri, headers: {cst.authHeader: '${cst.authTokenType} $token'});
      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data is List) {
          setState(() {
            _tutors = data.map<Map<String, dynamic>>((e) => Map<String, dynamic>.from(e)).toList();
            _loadingTutors = false;
          });
        } else {
          setState(() => _loadingTutors = false);
        }
      } else {
        setState(() => _loadingTutors = false);
      }
    } catch (e) {
      debugPrint('Error fetching tutors: $e');
      setState(() => _loadingTutors = false);
    }
  }

  Future<void> _selectDate(BuildContext context, TextEditingController controller) async {
    DateTime? pickedDate = await showDatePicker(
      context: context,
      initialDate: DateTime.now(),
      firstDate: DateTime(1900),
      lastDate: DateTime(2100),
    );
    if (pickedDate != null) {
      setState(() {
        controller.text = DateFormat('yyyy-MM-dd').format(pickedDate);
      });
    }
  }

  Future<void> _crearUsuario() async {
    if (!_formKey.currentState!.validate()) {
      return;
    }

    final Map<String, dynamic> userData = {
      "username": _generateRandomUsername(),
      "email": _emailController.text,
      "password1": _passwordController.text,
      "password2": _confirmPasswordController.text,
      "profile": {
        "nombre": _nombreController.text,
        "apellidos": _apellidosController.text,
        "dni_nie_pasaporte": _dniController.text,
        "fecha_nacimiento": _fechaNacimientoController.text.isNotEmpty
            ? _fechaNacimientoController.text
            : null,
        "hogar": int.tryParse(_hogar) ?? _hogar,
        "tipo": _rol == "Alumno" ? 0 : 1,
        "tutor": _selectedTutorId,
      }
    };
    String jsonBody = jsonEncode(userData);
    try {
      String token = await hb.getFromBox(boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) {
        throw Exception('Error: Missing access token.');
      }

      final url = Uri.parse(cst.uriRegisterUser);
      final response = await http.post(
        url,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: jsonBody,
      );

      if (response.statusCode == 201) {
        final respData = jsonDecode(response.body);
        int? createdUserId;

        if (respData is Map) {
          if (respData.containsKey('profile') && respData['profile'] is Map && respData['profile']['id'] != null) {
            createdUserId = respData['profile']['id'] is int ? respData['profile']['id'] as int : int.tryParse(respData['profile']['id'].toString());
          } else if (respData.containsKey('user_id')) {
            createdUserId = respData['user_id'] is int ? respData['user_id'] as int : int.tryParse(respData['user_id'].toString());
          } else if (respData.containsKey('profile') && respData['profile'] is Map && respData['profile']['user'] != null) {
            createdUserId = respData['profile']['user'] is int ? respData['profile']['user'] as int : int.tryParse(respData['profile']['user'].toString());
          }
        }

        if (_selectedTutorId != null && createdUserId != null) {
          final assignOk = await _assignTutor(_selectedTutorId!, createdUserId);
          if (assignOk) {
            _showSuccessDialog('Usuario creado y tutor asignado correctamente');
          } else {
            _showSuccessDialog('Usuario creado pero no se pudo asignar el tutor');
          }
        } else {
          _showSuccessDialog('Usuario creado con éxito');
        }
      } else {
        _handleError(response.body);
      }
    } catch (e) {
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text('Error'),
            content: Text('Error: $e'),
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
  }

  Future<bool> _assignTutor(int staffUserId, int normalUserId) async {
    try {
      final token = await hb.getFromBox(boxName: cst.tokenBoxName, key: cst.accessKey);
      if (token.isEmpty) throw Exception('Error: Missing access token.');

      final uri = Uri.parse(cst.uriAssignTutor);
      final body = jsonEncode({
        "staff_user_id": staffUserId,
        "normal_user_id": normalUserId,
      });

      final response = await http.post(
        uri,
        headers: {
          cst.authHeader: '${cst.authTokenType} $token',
          'Content-Type': 'application/json',
        },
        body: body,
      );

      if (response.statusCode == 200 || response.statusCode == 201 || response.statusCode == 204) {
        return true;
      } else {
        debugPrint('Assign tutor failed: ${response.statusCode} ${response.body}');
        return false;
      }
    } catch (e) {
      debugPrint('Assign tutor error: $e');
      return false;
    }
  }

  void _showSuccessDialog(String message) {
    showDialog(
      context: context,
      builder: (BuildContext context) {
        return AlertDialog(
          title: Center(
            child: Text(
              'Éxito',
              style: TextStyle(
                fontFamily: 'Poppins',
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Color(0xff2d3f69),
              ),
            ),
          ),
          content: Text(
            message,
            style: TextStyle(
              fontFamily: 'Poppins',
              fontSize: 16,
              fontWeight: FontWeight.w300,
              color: Colors.black,
            ),
          ),
          actions: [
            TextButton(
              onPressed: () {
                Navigator.of(context).pop();
                Navigator.of(context).pop();
              },
              child: Text(
                'Aceptar',
                style: TextStyle(
                  fontFamily: 'Poppins',
                  color: Color(0xff2d3f69),
                ),
              ),
            ),
          ],
        );
      },
    );
  }

  void _handleError(String responseBody) {
    try {
      final errorData = jsonDecode(responseBody);
      if (errorData is Map && errorData.containsKey('error')) {
        final errors = errorData['error'];
        List<String> errorMessages = [];

        if (errors is Map) {
          if (errors.containsKey('email') && errors['email'] is List) {
            for (var emailError in errors['email']) {
              if (emailError == 'Enter a valid email address.') {
                errorMessages.add('Introduce una dirección de correo válida');
              }
            }
          }

          if (errors.containsKey('password1') && errors['password1'] is List ) {
            for (var passwordError in errors['password1']) {
              if (passwordError == 'This password is too short. It must contain at least 8 characters.') {
                errorMessages.add('- La contraseña es muy corta, debe contener al menos 8 caracteres');
              } else if (passwordError == 'This password is too common.') {
                errorMessages.add('- La contraseña es muy común');
              } else if (passwordError == 'This password is entirely numeric.') {
                errorMessages.add('- La contraseña solamente contiene caracteres numéricos');
              }
            }
          }
          if (errors.containsKey('non_field_errors') && errors['non_field_errors'] is List ) {
            for (var passwordError in errors['non_field_errors']) {
              if (passwordError == 'The password is too similar to the email address.') {
                errorMessages.add('La contraseña es muy similar a la dirección de correo electrónico');
              } else if (passwordError == 'The two password fields didn\'t match.') {
                errorMessages.add('Las contraseñas no coinciden');
              }
            }
          }
        } else if (errors == 'NIF/DNI is required.') {
          errorMessages.add('Por favor, introduce un DNI/NIE');
        } else if (errors == 'Invalid NIF/DNI format.') {
          errorMessages.add('DNI inválido.\nPor favor, introduzca un DNI válido');
        } else if (errors == 'NIF/DNI contains invalid characters.') {
          errorMessages.add('El DNI contiene caracteres inválidos.\nPor favor, introduzca un DNI válido');
        } else if (errors == 'Invalid NIF/DNI control letter.') {
          errorMessages.add('El DNI contiene una letra de control inválida.\nPor favor, introduzca un DNI válido');
        }
        if (errorMessages.isNotEmpty) {
          showDialog(
            context: context,
            builder: (BuildContext context) {
              return AlertDialog(
                title: Center(
                  child: Text(
                    'Error',
                    style: TextStyle(
                      fontFamily: 'Poppins',
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                      color: Color(0xff2d3f69),
                    ),
                  ),
                ),
                content: SingleChildScrollView(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: errorMessages.map((message) {
                      return Text(
                        message,
                        textAlign: TextAlign.center,
                        style: TextStyle(
                          fontFamily: 'Poppins',
                          fontSize: 16,
                          fontWeight: FontWeight.w300,
                          color: Colors.black,
                        ),
                      );
                    }).toList(),
                  ),
                ),
                actions: [
                  TextButton(
                    onPressed: () {
                      Navigator.of(context).pop();
                    },
                    child: Text(
                      'Aceptar',
                      style: TextStyle(
                        fontFamily: 'Poppins',
                        color: Color(0xff2d3f69),
                      ),
                    ),
                  ),
                ],
              );
            },
          );
        }
      } else {
        // Si la estructura es distinta, mostrar el contenido bruto
        showDialog(
          context: context,
          builder: (BuildContext context) {
            return AlertDialog(
              title: Text('Error'),
              content: Text(responseBody),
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
    } catch (e) {
      showDialog(
        context: context,
        builder: (BuildContext context) {
          return AlertDialog(
            title: Text('Error'),
            content: Text('Error al procesar la respuesta del servidor: $e'),
            actions: [
              TextButton(
                onPressed: () {
                  Navigator.of(context).pop();
                },
                child: Text('Aceptar'),
              ),
            ],
          );
        },
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          'Añadir usuario',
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
      body: ListView(
        padding: EdgeInsets.all(16.0),
        children: <Widget>[
          Form(
            key: _formKey,
            child: Column(
              children: [
                _buildTextField("Nombre", _nombreController, true),
                _buildTextField("Apellidos", _apellidosController, true),
                _buildTextField("DNI/NIF", _dniController, true),
                _buildDateField("Fecha de nacimiento", _fechaNacimientoController, true),
                _buildDropdownFieldHogar(),
                _buildDropdownFieldRol(),
                _buildTextField("Email", _emailController, true),
                _buildDropdownFieldTutor(),
                _buildPasswordField("Contraseña", _passwordController, true),
                _buildPasswordField("Confirmar contraseña", _confirmPasswordController, true),
                SizedBox(height: 30),
                ElevatedButton(
                  onPressed: _crearUsuario,
                  style: ElevatedButton.styleFrom(
                    backgroundColor: const Color(0xff2d3f69),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(17.0),
                    ),
                    minimumSize: Size(double.infinity, 50),
                  ),
                  child: Text(
                    'Crear usuario',
                    style: TextStyle(
                      fontFamily: 'PoppinsLight',
                      color: Colors.white,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildTextField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, ingrese ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildPasswordField(String label, TextEditingController controller, bool isRequired) {
    ValueNotifier<bool> _obscureText = ValueNotifier<bool>(true);

    return ValueListenableBuilder<bool>(
      valueListenable: _obscureText,
      builder: (context, obscure, child) {
        return TextFormField(
          controller: controller,
          obscureText: obscure,
          decoration: InputDecoration(
            labelText: label,
            labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
            suffixIcon: IconButton(
              icon: Icon(
                obscure ? Icons.visibility_off : Icons.visibility,
                color: Color(0xff2d3f69),
              ),
              onPressed: () {
                _obscureText.value = !obscure;
              },
            ),
          ),
          validator: (value) {
            if (isRequired && (value == null || value.isEmpty)) {
              return 'Por favor, ingrese ${label.toLowerCase()}';
            }
            return null;
          },
        );
      },
    );
  }

  Widget _buildDateField(String label, TextEditingController controller, bool isRequired) {
    return TextFormField(
      controller: controller,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      readOnly: true,
      onTap: () => _selectDate(context, controller),
      validator: (value) {
        if (isRequired && (value == null || value.isEmpty)) {
          return 'Por favor, seleccione ${label.toLowerCase()}';
        }
        return null;
      },
    );
  }

  Widget _buildDropdownField(String label, String value, List<String> items, void Function(String?)? onChanged) {
    return DropdownButtonFormField<String>(
      value: value,
      decoration: InputDecoration(
        labelText: label,
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      onChanged: onChanged,
      items: items.map((item) {
        return DropdownMenuItem(
          child: Text(item),
          value: item,
        );
      }).toList(),
    );
  }

  Widget _buildDropdownFieldRol() {
    return DropdownButtonFormField<String>(
      value: _rol,
      decoration: InputDecoration(
        labelText: "Rol",
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      onChanged: (String? newValue) {
        setState(() {
          _rol = newValue!;
        });
      },
      items: ["Alumno", "Profesor"].map((item) {
        return DropdownMenuItem(
          child: Text(item),
          value: item,
        );
      }).toList(),
    );
  }

  Widget _buildDropdownFieldTutor() {
    if (_loadingTutors) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 12.0),
        child: Row(
          children: [
            SizedBox(width: 12),
            CircularProgressIndicator(),
            SizedBox(width: 12),
            Text('Cargando tutores...', style: TextStyle(fontFamily: 'PoppinsLight')),
          ],
        ),
      );
    }

    return DropdownButtonFormField<int?>(
      value: _selectedTutorId,
      decoration: InputDecoration(
        labelText: "Tutor",
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      onChanged: (int? newValue) {
        setState(() {
          _selectedTutorId = newValue;
        });
      },
      items: [
        DropdownMenuItem<int?>(
          child: Text('Sin tutor'),
          value: null,
        ),
        ..._tutors.map((tutor) {
          final display = '${tutor['nombre'] ?? ''} ${tutor['apellidos'] ?? ''}'.trim();
          final id = tutor['id'] is int ? tutor['id'] as int : int.tryParse(tutor['id'].toString());
          return DropdownMenuItem<int?>(
            child: Text(display),
            value: id,
          );
        }).toList(),
      ],
      validator: (value) {
        return null;
      },
    );
  }

  Widget _buildDropdownFieldHogar() {
    return DropdownButtonFormField<String>(
      value: _hogar,
      decoration: InputDecoration(
        labelText: "Hogar",
        labelStyle: TextStyle(fontFamily: 'PoppinsLight'),
      ),
      onChanged: (String? newValue) {
        setState(() {
          _hogar = newValue ?? '0';
        });
      },
      items: [
        DropdownMenuItem(
          child: Text('Pili Bergé'),
          value: '0',
        ),
        DropdownMenuItem(
          child: Text('Mechu Herrero'),
          value: '1',
        ),
      ],
    );
  }
}
