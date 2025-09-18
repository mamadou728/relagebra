class RelationalAlgebra:
    def __init__(self):
        self.name = ""
        self.attributes = []
        self.tuples = []
        self.relations = {}
    
    def create_relation(self, name, attributes, tuples):
        """Create a new relation"""
        relation = RelationalAlgebra()
        relation.name = name
        relation.attributes = attributes
        relation.tuples = tuples
        return relation
    
    def display(self):
        """Display relation in relation definition style"""
        if not self.tuples:
            print(f"{self.name} = {{{', '.join(self.attributes)}")
            print("}")
            return
        
        print(f"{self.name} = {{{', '.join(self.attributes)}")
        for tuple_data in self.tuples:
            values = []
            for attr in self.attributes:
                value = tuple_data.get(attr, '')
                if isinstance(value, str):
                    values.append(f'"{value}"')
                else:
                    values.append(str(value))
            print(f"  {', '.join(values)}")
        print("}")
    
    def parse_relations_and_query(self, text):
        """Parse relations and execute query from the new format"""
        lines = text.strip().split('\n')
        current_relation = None
        attributes = []
        tuples = []
        query_line = ""
        
        non_empty_lines = [line for line in lines if line.strip()]
        if non_empty_lines:
            query_line = non_empty_lines[-1].strip()
            lines = lines[:-1] if lines[-1].strip() == query_line else lines
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if '=' in line and '{' in line and '(' not in line:
                if current_relation:
                    self.relations[current_relation] = self.create_relation(current_relation, attributes, tuples)
                
                current_relation = line.split('=')[0].strip()
                attributes = []
                tuples = []
                
            elif current_relation and not attributes and line and not line.startswith('}'):
                attr_values = []
                current_attr = ""
                in_quotes = False
                
                i = 0
                while i < len(line):
                    char = line[i]
                    if char == "'" and (i == 0 or line[i-1] != '\\'):
                        in_quotes = not in_quotes
                    elif char == ',' and not in_quotes:
                        if current_attr.strip():
                            attr = current_attr.strip()
                            if attr.startswith("'") and attr.endswith("'"):
                                attr = attr[1:-1]
                            attr_values.append(attr)
                        current_attr = ""
                    else:
                        current_attr += char
                    i += 1
                
                if current_attr.strip():
                    attr = current_attr.strip()
                    if attr.startswith("'") and attr.endswith("'"):
                        attr = attr[1:-1]
                    attr_values.append(attr)
                
                attributes = attr_values
                
            elif '}' in line:
                if current_relation:
                    self.relations[current_relation] = self.create_relation(current_relation, attributes, tuples)
                    current_relation = None
                    
            elif current_relation and attributes:
                tuple_values = []
                current_value = ""
                in_quotes = False
                
                i = 0
                while i < len(line):
                    char = line[i]
                    if char == "'" and (i == 0 or line[i-1] != '\\'):
                        in_quotes = not in_quotes
                    elif char == ',' and not in_quotes:
                        if current_value.strip():
                            value = current_value.strip()
                            if value.startswith("'") and value.endswith("'"):
                                value = value[1:-1]
                            tuple_values.append(value)
                        current_value = ""
                    else:
                        current_value += char
                    i += 1
                
                if current_value.strip():
                    value = current_value.strip()
                    if value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    tuple_values.append(value)
                
                tuple_dict = {}
                for i, attr in enumerate(attributes):
                    if i < len(tuple_values):
                        value = tuple_values[i]
                        try:
                            if '.' in value:
                                tuple_dict[attr] = float(value)
                            else:
                                tuple_dict[attr] = int(value)
                        except:
                            tuple_dict[attr] = value
                
                if tuple_dict:
                    tuples.append(tuple_dict)
        
        if query_line:
            result = self.parse_and_execute_query(query_line)
            if result:
                print("// Result after execution")
                result.display()
            return result
        
        return None
    
    def parse_and_execute_query(self, query):
        """Parse and execute a relational algebra query"""
        query = query.strip()
        
        if ' union ' in query.lower():
            parts = query.lower().split(' union ', 1)
            left_query = query[:len(parts[0])].strip()
            right_query = query[len(parts[0]) + len(' union '):].strip()
            
            left_result = self.parse_and_execute_query(left_query)
            right_result = self.parse_and_execute_query(right_query)
            
            if left_result and right_result:
                return self.union(left_result, right_result)
        elif '∪' in query:
            parts = query.split('∪', 1)
            left_query = parts[0].strip()
            right_query = parts[1].strip()
            
            left_result = self.parse_and_execute_query(left_query)
            right_result = self.parse_and_execute_query(right_query)
            
            if left_result and right_result:
                return self.union(left_result, right_result)
        
        elif ('⋈' in query or '⨝' in query or ' join ' in query.lower()) and not (query.startswith('π') or query.startswith('σ') or query.lower().startswith('project') or query.lower().startswith('select')):
            join_symbol = None
            if '⋈' in query:
                join_symbol = '⋈'
            elif '⨝' in query:
                join_symbol = '⨝'
            else:
                parts = query.lower().split(' join ', 1)
                left_part = query[:len(parts[0])].strip()
                right_part = query[len(parts[0]) + len(' join '):].strip()

                condition = None
                if ' on ' in right_part.lower():
                    on_parts = right_part.lower().split(' on ', 1)
                    relation_part = right_part[:len(on_parts[0])].strip()
                    condition = right_part[len(on_parts[0]) + len(' on '):].strip()
                    right_part = relation_part
                
                left_result = self.parse_and_execute_query(left_part)
                right_result = self.parse_and_execute_query(right_part)

                if left_result and right_result:
                    return self.join(left_result, right_result, condition)

            if join_symbol:
                paren_count = 0
                split_pos = -1
                
                for i, char in enumerate(query):
                    if char == '(':
                        paren_count += 1
                    elif char == ')':
                        paren_count -= 1
                    elif paren_count == 0 and query[i:i+len(join_symbol)] == join_symbol:
                        split_pos = i
                        break
                
                if split_pos != -1:
                    left_part = query[:split_pos].strip()
                    right_part = query[split_pos + len(join_symbol):].strip()
                else:
                    parts = query.split(join_symbol, 1)
                    left_part = parts[0].strip()
                    right_part = parts[1].strip()
                
                condition = None
                if '=' in right_part and not right_part.startswith('('):
                    condition_parts = right_part.split(maxsplit=2)
                    if len(condition_parts) >= 2:
                        condition = condition_parts[0] + ' = ' + condition_parts[1]
                        right_relation = condition_parts[2] if len(condition_parts) > 2 else ""
                    else:
                        right_relation = right_part
                else:
                    right_relation = right_part
                
                left_result = self.parse_and_execute_query(left_part)
                right_result = self.parse_and_execute_query(right_relation.strip())
                
                if left_result and right_result:
                    return self.join(left_result, right_result, condition)
        
        elif (query.startswith('σ') or query.lower().startswith('sigma') or query.lower().startswith('select')) and '(' in query and ')' in query:
            if query.startswith('σ'):
                condition_part = query[1:]
            elif query.lower().startswith('sigma'):
                condition_part = query[5:]
            else:
                condition_part = query[6:]
            
            # Find the matching parentheses for the relation part
            paren_count = 0
            paren_start = -1
            
            # Find the first opening parenthesis for the relation
            for i, char in enumerate(condition_part):
                if char == '(':
                    if paren_start == -1:
                        paren_start = i
                    paren_count += 1
                elif char == ')':
                    paren_count -= 1
                    if paren_count == 0 and paren_start != -1:
                        # Found matching closing parenthesis
                        condition = condition_part[:paren_start].strip()
                        relation_part = condition_part[paren_start+1:i]
                        break
            else:
                # Fallback to old method if parentheses matching fails
                paren_idx = condition_part.rfind('(')
                condition = condition_part[:paren_idx].strip()
                relation_part = condition_part[paren_idx+1:-1]
            
            if '=' in condition:
                parts = condition.split('=', 1)
                attr = parts[0].strip()
                value = parts[1].strip()
                if value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                condition = f"{attr} = {value}"
            
            relation_result = self.parse_and_execute_query(relation_part.strip())
            if relation_result:
                return self.select(relation_result, condition)
        
        elif (query.startswith('π') or query.lower().startswith('pi') or query.lower().startswith('project')) and '(' in query and ')' in query:
            if query.startswith('π'):
                attr_part = query[1:]
            elif query.lower().startswith('pi'):
                attr_part = query[2:]
            else:
                attr_part = query[7:]
            
            # Find the matching parentheses for the relation part
            paren_count = 0
            paren_start = -1
            
            # Find the first opening parenthesis for the relation
            for i, char in enumerate(attr_part):
                if char == '(':
                    if paren_start == -1:
                        paren_start = i
                    paren_count += 1
                elif char == ')':
                    paren_count -= 1
                    if paren_count == 0 and paren_start != -1:
                        # Found matching closing parenthesis
                        attributes_str = attr_part[:paren_start].strip()
                        relation_part = attr_part[paren_start+1:i]
                        break
            else:
                # Fallback to old method if parentheses matching fails
                paren_idx = attr_part.rfind('(')
                attributes_str = attr_part[:paren_idx].strip()
                relation_part = attr_part[paren_idx+1:-1]
            
            attributes = [attr.strip() for attr in attributes_str.split(',')]
            
            relation_result = self.parse_and_execute_query(relation_part.strip())
            if relation_result:
                return self.project(relation_result, attributes)
        
        elif query.startswith('(') and query.endswith(')'):
            inner_query = query[1:-1].strip()
            return self.parse_and_execute_query(inner_query)
        
        elif query in self.relations:
            return self.relations[query]
        
        print(f"Could not parse query: {query}")
        return None
    
    def select(self, relation_name, condition):
        """Selection (σ): filter rows based on condition"""
        relation = self.relations[relation_name] if isinstance(relation_name, str) else relation_name
        
        operators = ['>=', '<=', '!=', '>', '<', '=']
        op = None
        attr = None
        value = None
        
        for operator in operators:
            if operator in condition:
                attr, value = condition.split(operator, 1)
                attr = attr.strip()
                value = value.strip()
                op = operator
                break
        
        try:
            if '.' in value:
                value = float(value)
            else:
                value = int(value)
        except:
            pass
        
        filtered = []
        for tuple_data in relation.tuples:
            if attr in tuple_data:
                tuple_val = tuple_data[attr]
                
                if op == '>' and tuple_val > value:
                    filtered.append(tuple_data.copy())
                elif op == '<' and tuple_val < value:
                    filtered.append(tuple_data.copy())
                elif op == '>=' and tuple_val >= value:
                    filtered.append(tuple_data.copy())
                elif op == '<=' and tuple_val <= value:
                    filtered.append(tuple_data.copy())
                elif op == '=' and tuple_val == value:
                    filtered.append(tuple_data.copy())
                elif op == '!=' and tuple_val != value:
                    filtered.append(tuple_data.copy())
        
        return self.create_relation(f"σ({condition})", relation.attributes, filtered)
    
    def project(self, relation_name, attributes):
        """Projection (π): select specific columns"""
        relation = self.relations[relation_name] if isinstance(relation_name, str) else relation_name
        
        projected = []
        seen = set()
        
        for tuple_data in relation.tuples:
            new_tuple = {}
            for attr in attributes:
                if attr in tuple_data:
                    new_tuple[attr] = tuple_data[attr]
            
            tuple_sig = tuple(new_tuple.get(attr, None) for attr in attributes)
            if tuple_sig not in seen:
                seen.add(tuple_sig)
                projected.append(new_tuple)
        
        return self.create_relation(f"π({','.join(attributes)})", attributes, projected)
    
    def join(self, rel1_name, rel2_name, condition=None):
        """Join (⋈): Natural join or conditional join"""
        rel1 = self.relations[rel1_name] if isinstance(rel1_name, str) else rel1_name
        rel2 = self.relations[rel2_name] if isinstance(rel2_name, str) else rel2_name
        if condition:
            if '=' not in condition:
                raise ValueError("Join condition must use '='")
            
            left_attr, right_attr = condition.split('=', 1)
            left_attr = left_attr.strip()
            right_attr = right_attr.strip()
            
            all_attrs = rel1.attributes[:]
            for attr in rel2.attributes:
                if attr not in all_attrs:
                    all_attrs.append(attr)
            
            result = []
            for t1 in rel1.tuples:
                for t2 in rel2.tuples:
                    if left_attr in t1 and right_attr in t2 and t1[left_attr] == t2[right_attr]:
                        new_tuple = t1.copy()
                        for attr in rel2.attributes:
                            if attr not in new_tuple:
                                new_tuple[attr] = t2[attr]
                        result.append(new_tuple)
        else:
            common_attrs = set(rel1.attributes) & set(rel2.attributes)
            all_attrs = rel1.attributes + [attr for attr in rel2.attributes if attr not in common_attrs]
            
            result = []
            for t1 in rel1.tuples:
                for t2 in rel2.tuples:
                    if all(t1.get(attr) == t2.get(attr) for attr in common_attrs):
                        new_tuple = t1.copy()
                        for attr in rel2.attributes:
                            if attr not in common_attrs:
                                new_tuple[attr] = t2[attr]
                        result.append(new_tuple)
        
        return self.create_relation(f"{rel1.name} ⋈ {rel2.name}", all_attrs, result)
    
    def union(self, rel1_name, rel2_name):
        """Union (⋃): combine tuples from both relations"""
        rel1 = self.relations[rel1_name] if isinstance(rel1_name, str) else rel1_name
        rel2 = self.relations[rel2_name] if isinstance(rel2_name, str) else rel2_name
        
        if len(rel1.attributes) != len(rel2.attributes):
            raise ValueError("Relations must have the same number of attributes for union")
        
        combined = []
        seen = set()
        
        new_attributes = rel1.attributes
        
        for tuple_data in rel1.tuples + rel2.tuples:
            new_tuple = {}
            
            if rel1.attributes != rel2.attributes:
                for i, attr in enumerate(new_attributes):
                    old_attr = list(tuple_data.keys())[i]
                    new_tuple[attr] = tuple_data[old_attr]
            else:
                new_tuple = tuple_data.copy()

            tuple_sig = tuple(new_tuple.get(attr) for attr in new_attributes)
            if tuple_sig not in seen:
                seen.add(tuple_sig)
                combined.append(new_tuple)
        
        return self.create_relation(f"{rel1.name} ⋃ {rel2.name}", new_attributes, combined)
    
    def intersection(self, rel1_name, rel2_name):
        """Intersection (∩): tuples present in both relations"""
        rel1 = self.relations[rel1_name] if isinstance(rel1_name, str) else rel1_name
        rel2 = self.relations[rel2_name] if isinstance(rel2_name, str) else rel2_name
        
        # Check schema compatibility
        if rel1.attributes != rel2.attributes:
            raise ValueError("Relations must have same attributes for intersection")
        
        # Find common tuples
        rel2_tuples = set()
        for tuple_data in rel2.tuples:
            tuple_sig = tuple(tuple_data.get(attr) for attr in rel1.attributes)
            rel2_tuples.add(tuple_sig)
        
        common = []
        for tuple_data in rel1.tuples:
            tuple_sig = tuple(tuple_data.get(attr) for attr in rel1.attributes)
            if tuple_sig in rel2_tuples:
                common.append(tuple_data.copy())
        
        return self.create_relation(f"{rel1.name} ∩ {rel2.name}", rel1.attributes, common)
    
    def difference(self, rel1_name, rel2_name):
        """Difference (−): tuples in rel1 but not in rel2"""
        rel1 = self.relations[rel1_name] if isinstance(rel1_name, str) else rel1_name
        rel2 = self.relations[rel2_name] if isinstance(rel2_name, str) else rel2_name
        
        # Check schema compatibility
        if rel1.attributes != rel2.attributes:
            raise ValueError("Relations must have same attributes for difference")
        
        # Find tuples in rel1 but not in rel2
        rel2_tuples = set()
        for tuple_data in rel2.tuples:
            tuple_sig = tuple(tuple_data.get(attr) for attr in rel1.attributes)
            rel2_tuples.add(tuple_sig)
        
        diff = []
        for tuple_data in rel1.tuples:
            tuple_sig = tuple(tuple_data.get(attr) for attr in rel1.attributes)
            if tuple_sig not in rel2_tuples:
                diff.append(tuple_data.copy())
        
        return self.create_relation(f"{rel1.name} − {rel2.name}", rel1.attributes, diff)


def main():
    db = RelationalAlgebra()
    
    print("=== Testing Different Relational Algebra Queries ===")
    
    # Test 1: Simple projection
    print("\n--- Test 1: πName(Student) ---")
    test1 = """
Student = {
ID, Name, Age, Major
'1', 'Alice', '20', 'CS'
'2', 'Bob', '22', 'Math'
'3', 'Carol', '19', 'CS'
}

πName(Student)
"""
    db.parse_relations_and_query(test1)
    
    # Test 2: Union of projections
    print("\n--- Test 2: πName(Student) ∪ πProfessor(Courses) ---")
    test2 = """
Student = {
Name, Age, Major
'Alice', '20', 'CS'
'Bob', '22', 'Math'
}

Courses = {
Professor, CourseName
'Dr. Smith', 'Database'
'Dr. White', 'Calculus'
}

πName(Student) ∪ πProfessor(Courses)
"""
    db.parse_relations_and_query(test2)
    
    # Test 3: Selection with projection
    print("\n--- Test 3: πName(σMajor='CS'(Student)) ---")
    test3 = """
Student = {
ID, Name, Age, Major
'1', 'Alice', '20', 'CS'
'2', 'Bob', '22', 'Math'
'3', 'Carol', '19', 'CS'
}

πName(σMajor='CS'(Student))
"""
    db.parse_relations_and_query(test3)
    
    # Test 4: Selection with 'select' keyword and different operator
    print("\n--- Test 4: select Age > 30 (Employees) ---")
    test4 = """
Employees = {
EID, Name, Age
'E1', 'John', 32
'E2', 'Alice', 28
'E3', 'Bob', 29
}

select Age > 30 (Employees)
"""
    db.parse_relations_and_query(test4)

    # Test 5: Union with complex selection
    print("\n--- Test 5: project Name (select Age > 20 (Student)) union project Name (select Major='CS' (Student)) ---")
    test5 = """
Student = {
ID, Name, Age, Major
'1', 'Alice', '20', 'CS'
'2', 'Bob', '22', 'Math'
'3', 'Carol', '19', 'CS'
'4', 'David', '23', 'Physics'
}

project Name (select Age > 20 (Student)) union project Name (select Major='CS' (Student))
"""
    db.parse_relations_and_query(test5)

    # Test 6: Simple project with word syntax
    print("\n--- Test 6: project Name, Major (Student) ---")
    test6 = """
Student = {
ID, Name, Age, Major
'1', 'Alice', '20', 'CS'
'2', 'Bob', '22', 'Math'
'3', 'Carol', '19', 'CS'
'4', 'David', '23', 'Physics'
}

project Name, Major (Student)
"""
    db.parse_relations_and_query(test6)

    # Test 7: Complex query using only word syntax
    print("\n--- Test 7: project Professor (select CourseName='Database' (Courses)) ---")
    test7 = """
Courses = {
CourseID, CourseName, Professor
'C101', 'Database', 'Dr. Smith'
'C102', 'Calculus', 'Dr. White'
'C103', 'Database', 'Dr. Johnson'
'C104', 'Physics', 'Dr. Brown'
}

project Professor (select CourseName='Database' (Courses))
"""
    db.parse_relations_and_query(test7)


if __name__ == "__main__":
    main()